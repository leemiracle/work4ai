# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [BUILD.md](BUILD.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LINUX_INSTALL.md](LINUX_INSTALL.md)
- [LinuxGPU.md](LinuxGPU.md)
- [README.md](README.md)
- [src/visualization/CMakeLists.txt](src/visualization/CMakeLists.txt)
- [userguide/README.md](userguide/README.md)
- [userguide/SUMMARY.md](userguide/SUMMARY.md)
- [userguide/image_classifier/advanced-usage.md](userguide/image_classifier/advanced-usage.md)
- [userguide/image_classifier/export-coreml.md](userguide/image_classifier/export-coreml.md)
- [userguide/image_similarity/export-coreml.md](userguide/image_similarity/export-coreml.md)
- [userguide/style_transfer/README.md](userguide/style_transfer/README.md)
- [userguide/style_transfer/how-it-works.md](userguide/style_transfer/how-it-works.md)
- [userguide/style_transfer/images/stylized_sframe.png](userguide/style_transfer/images/stylized_sframe.png)

</details>



This page provides a comprehensive guide to getting started with Turi Create, a machine learning framework designed to simplify the development of custom machine learning models. This page covers installation, basic usage examples, and introduces key concepts needed to begin working with Turi Create. For information about specific ML models and their implementation details, refer to the individual toolkit pages in section [4](#4).

## What is Turi Create?

Turi Create simplifies the development of custom machine learning models. The framework is designed so that you don't have to be a machine learning expert to add recommendations, object detection, image classification, image similarity, or activity classification capabilities to your app.

Key features include:
- **Easy-to-use**: Focus on tasks instead of algorithms
- **Visual**: Built-in streaming visualizations for data exploration
- **Flexible**: Support for text, images, audio, video, and sensor data
- **Fast and Scalable**: Work with large datasets on a single machine
- **Ready to Deploy**: Export models to Core ML for use in iOS, macOS, watchOS, and tvOS apps

Sources: [README.md:1-20](), [userguide/README.md:1-22]()

## System Architecture Overview

Before diving into installation and usage, understanding the high-level architecture of Turi Create can be helpful.

### Turi Create Architecture Diagram

```mermaid
graph TD
    TC["turicreate"]
    SFrameModule["SFrame Module"]
    Toolkits["ML Toolkits"]
    CoreML["CoreML Export"]
    
    TC --> SFrameModule
    TC --> Toolkits
    TC --> CoreML
    
    SFrameModule --> SFrame["tc.SFrame"]
    SFrameModule --> SArray["tc.SArray"]
    
    Toolkits --> CV["Computer Vision"]
    Toolkits --> Audio["Audio Analysis"]
    Toolkits --> TimeSeries["Time Series"]
    Toolkits --> ClassReg["Classification/Regression"]
    
    CV --> ImgClass["image_classifier.create()"]
    CV --> ObjDet["object_detector.create()"]
    CV --> ImgSim["image_similarity.create()"]
    CV --> StyleTrans["style_transfer.create()"]
    
    Audio --> SoundClass["sound_classifier.create()"]
    
    TimeSeries --> ActClass["activity_classifier.create()"]
    
    ClassReg --> Classifier["classifier.create()"]
    ClassReg --> Regression["regression.create()"]
    
    CoreML --> ExportFunc["model.export_coreml()"]
```

Sources: [README.md:22-39](), [userguide/SUMMARY.md:15-74]()

## System Requirements

Turi Create supports:
- macOS 10.12+
- Linux (with glibc 2.10+)
- Windows 10 (via WSL)

Requirements:
- Python 2.7, 3.5, 3.6, 3.7, 3.8
- x86_64 architecture
- At least 4 GB of RAM

Sources: [README.md:66-82]()

## Installation

We recommend using virtualenv to install and use Turi Create:

### macOS and Linux Installation

```bash
# Install virtualenv
pip install virtualenv

# Create a Python virtual environment
cd ~
virtualenv venv

# Activate your virtual environment
source ~/venv/bin/activate

# Install Turi Create
pip install -U turicreate
```

### Anaconda Installation

```bash
conda create -n virtual_environment_name anaconda
conda activate virtual_environment_name
pip install -U turicreate
```

For detailed Linux installation instructions, see [LINUX_INSTALL.md:1-219]().

Sources: [README.md:84-117](), [LINUX_INSTALL.md:1-219]()

## Basic Usage Workflow

The typical workflow in Turi Create follows these steps:

### Turi Create Workflow Diagram

```mermaid
flowchart LR
    DataFiles["Data Files"] --> DataLoad["Load Data"] --> SFrame["SFrame"] --> ModelCreate["Create Model"] --> Model["Model"] 
    Model --> Predict["model.predict()"]
    Model --> Evaluate["model.evaluate()"]
    Model --> Save["model.save()"]
    Model --> Export["model.export_coreml()"]
    Export --> CoreMLModel["MyModel.mlmodel"]
    CoreMLModel --> AppleApp["iOS/macOS App"]
```

Sources: [README.md:40-60](), [userguide/style_transfer/README.md:16-40]()

### Example: Image Classification

Here's a simple example of using Turi Create to create an image classifier:

```python
import turicreate as tc

# Load data 
data = tc.SFrame('photoLabel.sframe')

# Create a model
model = tc.image_classifier.create(data, target='photoLabel')

# Make predictions
predictions = model.predict(data)

# Export to Core ML
model.export_coreml('MyClassifier.mlmodel')
```

This code loads labeled image data, creates an image classification model, makes predictions on the dataset, and exports the model for use in Apple apps.

Sources: [README.md:46-60]()

## Core Data Structures

### SFrame and SArray

The primary data structures in Turi Create are:

- **SFrame**: A scalable, tabular, column-mutable dataframe object. SFrame is designed to handle large datasets efficiently by storing data on disk rather than in memory.
- **SArray**: A size-immutable array that forms the columns of an SFrame.

You can create an SFrame from:
- CSV files
- SFrame directory archives
- General text files
- Python dictionaries
- pandas DataFrames
- JSON

For working with images, use the `tc.load_images()` function to load image data into an SFrame.

Sources: [userguide/README.md:23-44]()

### Example: Loading Data

```python
# Load images from a directory
images = tc.load_images('images_directory/')

# Add a label column based on the directory structure
images['label'] = images['path'].apply(lambda path: path.split('/')[-2])

# Or load from CSV
data = tc.SFrame.read_csv('data.csv')
```

## Available Models

Turi Create provides several ML toolkits for specific tasks:

| ML Task | Function | Description |
|---------|----------|-------------|
| Image Classification | `tc.image_classifier.create()` | Label images |
| Object Detection | `tc.object_detector.create()` | Recognize objects within images |
| Style Transfer | `tc.style_transfer.create()` | Stylize images |
| Image Similarity | `tc.image_similarity.create()` | Find similar images |
| Activity Classification | `tc.activity_classifier.create()` | Detect activity using sensors |
| Sound Classification | `tc.sound_classifier.create()` | Classify sounds |
| Recommender | `tc.recommender.create()` | Personalize choices for users |
| Text Classifier | `tc.text_classifier.create()` | Analyze sentiment of messages |
| Classifier | `tc.classifier.create()` | Predict a label |
| Regression | `tc.regression.create()` | Predict numeric values |
| Clustering | `tc.kmeans.create()` | Group similar data points |

Sources: [README.md:22-38](), [userguide/SUMMARY.md:15-74]()

## GPU Support

Turi Create does not require a GPU, but certain models can be accelerated by using a GPU:

- On macOS 10.13+: Image Classification, Image Similarity, Sound Classification
- On macOS 10.14+ (discrete GPUs) and 10.15+ (integrated GPUs): Activity Classification, Object Detection, One Shot Object Detection, Style Transfer
- On Linux: Activity Classification, Drawing Classification, Image Classification, Image Similarity, Object Detection, One Shot Object Detection, Sound Classification, Style Transfer

For Linux GPU support, you need to:
1. Install CUDA and cuDNN
2. Add CUDA to your `LD_LIBRARY_PATH`
3. Uninstall tensorflow and install tensorflow-gpu

Full instructions are available in [LinuxGPU.md:1-25]().

Sources: [README.md:125-141](), [LinuxGPU.md:1-25]()

## Exporting to Core ML

One of the key features of Turi Create is the ability to export models to Core ML for use in iOS, macOS, watchOS, and tvOS apps.

To export a model:

```python
model.export_coreml('MyModel.mlmodel')
```

Once exported, you can use the model in your Apple apps with just a few lines of code:

```swift
let model = try VNCoreMLModel(for: MyClassifier().model)

let request = VNCoreMLRequest(model: model, completionHandler: { [weak self] request, error in
    self?.processClassifications(for: request, error: error)
})
request.imageCropAndScaleOption = .centerCrop
```

For more details on using exported models in iOS applications, see the example code in [userguide/image_classifier/export-coreml.md:19-26]() and [userguide/image_similarity/export-coreml.md:16-52]().

Sources: [README.md:61-63](), [userguide/image_classifier/export-coreml.md:1-33](), [userguide/image_similarity/export-coreml.md:1-54]()

## Advanced Features

### Data Annotation

Turi Create provides an annotation utility for data labeling:

```python
# Launch annotation interface
annotated_data = tc.image_classifier.annotate(data)

# If you forget to assign the output
tc.image_classifier.annotate(data)
# Recover annotations
annotated_data = tc.image_classifier.recover_annotation()
```

Sources: [userguide/image_classifier/advanced-usage.md:7-43]()

### Model Selection

You can select different pre-trained models for some tasks:

```python
# Use squeezenet instead of the default model
model = tc.image_classifier.create(
         train_data, target='label', model='squeezenet_v1.1')
```

Sources: [userguide/image_classifier/advanced-usage.md:46-66]()

### GPU Configuration

Configure GPU usage with:

```python
# Use all GPUs (default)
tc.config.set_num_gpus(-1)

# Use only 1 GPU
tc.config.set_num_gpus(1)

# Use CPU
tc.config.set_num_gpus(0)
```

Sources: [userguide/image_classifier/advanced-usage.md:68-85](), [LinuxGPU.md:1-25]()

## Building from Source

If you want to build Turi Create from source or contribute to the project, see the detailed instructions in [BUILD.md:1-139]().

## Next Steps

After getting started with Turi Create, you may want to explore:

- [Data Structures](#2.1) - Learn more about SFrame and SArray
- [Machine Learning Toolkits](#4) - Explore the various ML toolkits available
- [Model Deployment](#5.1) - Get details on deploying models with Core ML

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LinuxGPU.md](LinuxGPU.md)
- [README.md](README.md)
- [src/core/storage/query_engine/operators/lambda_transform.hpp](src/core/storage/query_engine/operators/lambda_transform.hpp)
- [src/core/storage/sframe_data/sframe_constants.cpp](src/core/storage/sframe_data/sframe_constants.cpp)
- [src/core/storage/sframe_data/sframe_constants.hpp](src/core/storage/sframe_data/sframe_constants.hpp)
- [src/core/storage/sframe_interface/unity_sframe.cpp](src/core/storage/sframe_interface/unity_sframe.cpp)
- [src/core/storage/sframe_interface/unity_sframe.hpp](src/core/storage/sframe_interface/unity_sframe.hpp)
- [src/model_server/lib/api/unity_sframe_interface.hpp](src/model_server/lib/api/unity_sframe_interface.hpp)
- [src/python/turicreate/_cython/cy_sframe.pxd](src/python/turicreate/_cython/cy_sframe.pxd)
- [src/python/turicreate/_cython/cy_sframe.pyx](src/python/turicreate/_cython/cy_sframe.pyx)
- [src/python/turicreate/data_structures/__init__.py](src/python/turicreate/data_structures/__init__.py)
- [src/python/turicreate/data_structures/sarray.py](src/python/turicreate/data_structures/sarray.py)
- [src/python/turicreate/data_structures/serialization.py](src/python/turicreate/data_structures/serialization.py)
- [src/python/turicreate/data_structures/sframe.py](src/python/turicreate/data_structures/sframe.py)
- [src/python/turicreate/test/test_sarray.py](src/python/turicreate/test/test_sarray.py)
- [src/python/turicreate/test/test_sframe.py](src/python/turicreate/test/test_sframe.py)
- [src/visualization/client/Turi Create Visualization.xcodeproj/project.pbxproj](src/visualization/client/Turi Create Visualization.xcodeproj/project.pbxproj)
- [userguide/README.md](userguide/README.md)
- [userguide/SUMMARY.md](userguide/SUMMARY.md)
- [userguide/image_classifier/advanced-usage.md](userguide/image_classifier/advanced-usage.md)
- [userguide/image_classifier/export-coreml.md](userguide/image_classifier/export-coreml.md)
- [userguide/image_similarity/export-coreml.md](userguide/image_similarity/export-coreml.md)
- [userguide/style_transfer/README.md](userguide/style_transfer/README.md)
- [userguide/style_transfer/how-it-works.md](userguide/style_transfer/how-it-works.md)
- [userguide/style_transfer/images/stylized_sframe.png](userguide/style_transfer/images/stylized_sframe.png)

</details>



This page explains the fundamental concepts and terminology used throughout Turi Create. It provides an overview of the core data structures, how they relate to each other, and the typical workflow for creating and deploying machine learning models with Turi Create. For details on installation and basic setup, see [Getting Started](#1.1).

## Core Data Structures

Turi Create offers two primary data structures that form the foundation of all data manipulation and model training: SFrame and SArray.

```mermaid
flowchart TD
    subgraph "Turi Create Data Structures"
        SFrame["SFrame
        (Scalable DataFrame)"]
        SArray["SArray
        (Scalable Array)"]
        
        SFrame -- "contains columns of" --> SArray
        SArray -- "can be combined to make" --> SFrame
    end
    
    subgraph "Supported Types"
        Numeric["Numeric 
        (int, float)"]
        Text["Text (str)"]
        List["List"]
        Dict["Dictionary"]
        Image["Image"]
        Array["Array"]
        DateTime["DateTime"]
    end
    
    SArray -- "can contain" --> Numeric
    SArray -- "can contain" --> Text
    SArray -- "can contain" --> List
    SArray -- "can contain" --> Dict
    SArray -- "can contain" --> Image
    SArray -- "can contain" --> Array
    SArray -- "can contain" --> DateTime
```

Sources: [src/python/turicreate/data_structures/sframe.py:186-347](). [src/python/turicreate/data_structures/sarray.py:90-371]()

### SFrame

SFrame (Scalable DataFrame) is a tabular, column-mutable dataframe object that can scale to big data. Unlike traditional in-memory data structures, SFrame is designed to handle datasets larger than available RAM:

- **Column-wise Storage**: Data in SFrame is stored column-wise for efficient access and modification.
- **Persistent Storage**: Uses disk storage to avoid being constrained by memory size.
- **Immutable Rows, Mutable Columns**: Individual rows cannot be changed, but columns can be added or removed easily.
- **Distributed Processing**: Operations are automatically parallelized when possible.

SFrames support loading data from multiple sources:
- CSV files
- JSON
- SQL databases
- SFrame archive files
- Python dictionaries
- Pandas DataFrames

#### Example SFrame Creation

```python
# From a dictionary
sf = turicreate.SFrame({'id':[1,2,3], 'val':['A','B','C']})

# From a CSV file
sf = turicreate.SFrame.read_csv('data.csv')

# From an existing SFrame archive
sf = turicreate.load_sframe('my_sframe_directory')
```

Sources: [src/python/turicreate/data_structures/sframe.py:186-373](). [src/python/turicreate/test/test_sframe.py:134-156]()

### SArray

SArray (Scalable Array) is an immutable, homogeneously-typed array object that's also backed by persistent storage. Each column in an SFrame is an SArray:

- **Homogeneous Type**: All elements in an SArray must be of the same type.
- **Missing Value Support**: Fully supports `None` values (equivalent to null or NA in other systems).
- **Random Access**: Supports efficient random access to elements.
- **Lazy Evaluation**: Some operations are performed lazily for better performance.

SArrays support a wide variety of data types:
- Numeric types (int, float)
- String
- List
- Dictionary
- Array/Vector (for storing numeric vectors)
- Image
- DateTime

#### Example SArray Creation

```python
# From a list
sa = turicreate.SArray([1, 2, 3, 4, 5])

# From a file
sa = turicreate.SArray('data.txt')

# From a numpy array
sa = turicreate.SArray(numpy.array([1, 2, 3]))
```

Sources: [src/python/turicreate/data_structures/sarray.py:90-371](). [src/python/turicreate/test/test_sarray.py:127-313]()

## Data Operations

Turi Create provides numerous operations for manipulating and analyzing data in SFrames and SArrays:

```mermaid
flowchart TD
    subgraph "Data Manipulation Operations"
        Load["Data Loading
        - read_csv()
        - load_sframe()"]
        
        Transform["Data Transformation
        - transform()
        - apply()
        - filter()"]
        
        Aggregate["Aggregation
        - groupby_aggregate()
        - sum(), mean(), etc."]
        
        Join["Joining
        - join()
        - append()"]
        
        Save["Saving
        - save()
        - export_csv()"]
    end
    
    Load --> Transform
    Transform --> Aggregate
    Transform --> Join
    Aggregate --> Save
    Join --> Save
```

Sources: [src/python/turicreate/data_structures/sframe.py:373-727](). [src/core/storage/sframe_interface/unity_sframe.hpp:113-345]()

### Column Operations

SFrames support various operations for working with columns:

- **Adding columns**: `add_column()`, `add_columns()`
- **Selecting columns**: `select_column()`, `select_columns()`
- **Removing columns**: `remove_column()`
- **Renaming columns**: `rename()`
- **Type conversion**: `.astype()`

### Row Operations

The following operations let you work with rows in SFrames:

- **Filtering rows**: Using logical conditions like `sf[sf['age'] > 25]`
- **Iterating**: SFrames and SArrays are iterable (though not efficient for large data)
- **Sampling**: `sample()`, `random_split()`
- **Head/Tail**: `head()`, `tail()` to view the beginning or end of the data
- **Sorting**: `sort()`

### Transformation and Aggregation

For more complex operations:

- **Applying functions**: `apply()` or `transform()` to apply a function to each row
- **Grouping**: `groupby_aggregate()` for group-based aggregations
- **Joining**: `join()` for combining datasets

Sources: [src/python/turicreate/data_structures/sframe.py:523-644](). [src/core/storage/sframe_interface/unity_sframe.cpp:301-344]()

## Machine Learning Workflow

The typical workflow with Turi Create involves the following steps:

```mermaid
flowchart LR
    Data["Data
    Preparation"] --> Model["Model
    Creation"]
    Model --> Evaluate["Model
    Evaluation"]
    Evaluate --> Deploy["Model
    Deployment"]
    
    subgraph "Data Stage"
        LoadData["Load Data
        - SFrame.read_csv()
        - load_images()"]
        Clean["Clean & Transform
        - fill_missing
        - drop_missing_values
        - transform"]
        Split["Split Data
        - random_split()"]
    end
    
    subgraph "Model Stage"
        CreateModel["Create Model
        - create()"]
        Train["Train Model
        - automatic with create()"]
    end
    
    subgraph "Evaluation Stage"
        Metrics["Evaluate Metrics
        - evaluate()"]
        Visualize["Visualize Results
        - show()
        - explore()"]
    end
    
    subgraph "Deployment Stage"
        Save["Save Model
        - save()"]
        Export["Export to Core ML
        - export_coreml()"]
    end
    
    Data --> LoadData
    LoadData --> Clean
    Clean --> Split
    Split --> Model
    
    Model --> CreateModel
    CreateModel --> Train
    Train --> Evaluate
    
    Evaluate --> Metrics
    Metrics --> Visualize
    Visualize --> Deploy
    
    Deploy --> Save
    Save --> Export
```

Sources: [README.md:9-69](). [userguide/style_transfer/README.md:17-41](). [userguide/image_classifier/export-coreml.md:1-16]()

### 1. Data Preparation

The first step is to prepare your data:

- **Loading data**: Import from files, databases, or other sources using SFrame's methods
- **Cleaning data**: Handle missing values, outliers, and other data quality issues
- **Feature engineering**: Transform raw data into useful features
- **Splitting data**: Divide data into training and testing sets

### 2. Model Creation

Turi Create provides specialized toolkits for different tasks:

- **Image Classification**: `turicreate.image_classifier`
- **Object Detection**: `turicreate.object_detector`
- **Style Transfer**: `turicreate.style_transfer`
- **Recommendation**: `turicreate.recommender`
- **Activity Classification**: `turicreate.activity_classifier`
- **Text Classification**: `turicreate.text_classifier`
- **And more...**: See [Machine Learning Toolkits](#4) for complete list

Creating models typically follows a consistent pattern:

```python
# Example for image classification
model = turicreate.image_classifier.create(
    train_data,
    target='label',
    model='resnet-50'
)
```

### 3. Model Evaluation

After creating a model, evaluate its performance:

- **Evaluation metrics**: Use `model.evaluate(test_data)` to get metrics
- **Visualization**: Many models support `show()` or `explore()` methods
- **Prediction**: Test on new data with `model.predict()`

### 4. Model Deployment

Finally, deploy your model:

- **Save the model**: `model.save('model.model')` to save for later use in Turi Create
- **Export to Core ML**: `model.export_coreml('Model.mlmodel')` for use in Apple apps

Sources: [userguide/style_transfer/README.md:36-41](). [userguide/image_classifier/export-coreml.md:1-16]()

## System Architecture

Under the hood, Turi Create uses a layered architecture to handle data and models efficiently:

```mermaid
flowchart TD
    subgraph "Python API Layer"
        SFramePy["SFrame (Python)"]
        SArrayPy["SArray (Python)"]
        ModelsPy["ML Models (Python)"]
    end
    
    subgraph "C++ Core Layer"
        UnitySFrame["unity_sframe"]
        UnitySArray["unity_sarray"]
        CoreAlgorithms["Core ML Algorithms"]
        QueryEngine["Query Engine
        - Planner
        - Operators"]
    end
    
    subgraph "Storage Layer"
        SFrameStorage["SFrame Storage"]
        SArrayStorage["SArray Storage"]
        ModelStorage["Model Storage"]
    end
    
    SFramePy --> UnitySFrame
    SArrayPy --> UnitySArray
    ModelsPy --> CoreAlgorithms
    
    UnitySFrame --> QueryEngine
    UnitySArray --> QueryEngine
    CoreAlgorithms --> QueryEngine
    
    QueryEngine --> SFrameStorage
    QueryEngine --> SArrayStorage
    CoreAlgorithms --> ModelStorage
```

Sources: [src/python/turicreate/data_structures/sframe.py:728-984](). [src/core/storage/sframe_interface/unity_sframe.cpp:52-146](). [src/core/storage/query_engine/operators/lambda_transform.hpp:28-173]()

### Python to C++ Bridge

Turi Create bridges Python and C++ for performance:

- **Python Interface**: Provides user-friendly access through Python classes
- **C++ Core**: Implements the actual logic for data manipulation and model training
- **Proxy Mechanism**: Uses a proxy pattern to connect Python objects to C++ implementations

### Query Execution Engine

Data operations are executed through a query engine:

- **Lazy Evaluation**: Many operations create a query plan rather than executing immediately
- **Optimization**: The query engine optimizes the plan before execution
- **Parallel Execution**: Operations are automatically parallelized when possible

### Storage Management

Data is managed efficiently through:

- **Block-based Storage**: Data is stored in blocks on disk
- **Memory Mapping**: Uses memory mapping for efficient access
- **Caching**: Implements caching strategies for frequently accessed data

Sources: [src/python/turicreate/_cython/cy_sframe.pyx:39-73](). [src/core/storage/sframe_data/sframe_constants.hpp:13-47]()

## GPU Acceleration

Turi Create can leverage GPUs to accelerate certain operations, particularly for deep learning-based models:

- **Automatic GPU Detection**: On macOS 10.13+, Turi Create automatically uses available GPUs
- **Linux GPU Support**: On Linux, NVIDIA GPUs can be used with proper setup
- **GPU-Accelerated Models**: Models like image classifiers, style transfer, and object detection benefit significantly from GPU acceleration

To control GPU usage:

```python
# Use all available GPUs (default)
turicreate.config.set_num_gpus(-1)

# Use only CPU
turicreate.config.set_num_gpus(0)
```

Sources: [LinuxGPU.md:1-27](). [userguide/image_classifier/advanced-usage.md:68-86]()

## Serialization and Persistence

Turi Create provides several options for saving and loading data and models:

| Format | Description | Use Case |
|--------|-------------|----------|
| SFrame/SArray format | Native binary format | Best for reloading into Turi Create |
| CSV | Comma-separated values | Interoperability with other tools |
| JSON | JavaScript Object Notation | Web services, configuration |
| Core ML model | Apple's model format | Deployment to iOS/macOS apps |

Example of saving and loading data:

```python
# Save an SFrame
sf.save('data.sframe')

# Load an SFrame
sf = turicreate.load_sframe('data.sframe')

# Export to CSV
sf.export_csv('data.csv')
```

Models can be serialized similarly:

```python
# Save a model
model.save('model.model')

# Load a model
model = turicreate.load_model('model.model')

# Export to Core ML
model.export_coreml('Model.mlmodel')
```

Python objects like SFrames can also be serialized using pickle when properly configured:

```python
import pickle
from turicreate.data_structures import serialization

# Enable SFrame serialization to a specific directory
serialization.enable_sframe_serialization('/path/to/serialization/dir')

# Now you can pickle SFrames
s = pickle.dumps(my_sframe)
```

Sources: [src/python/turicreate/data_structures/serialization.py:14-73](). [src/core/storage/sframe_interface/unity_sframe.cpp:319-344]()

## Summary

This page covered the key concepts in Turi Create:

1. **Core Data Structures**: SFrame and SArray, which provide scalable data manipulation
2. **Data Operations**: Ways to transform, aggregate, and analyze data
3. **Machine Learning Workflow**: From data preparation to model deployment
4. **System Architecture**: How the Python API connects to the C++ core
5. **GPU Acceleration**: Using GPUs for faster model training
6. **Serialization**: Saving and loading data and models

Understanding these concepts provides the foundation for using Turi Create effectively for machine learning tasks. For more information on specific toolkits, see [Machine Learning Toolkits](#4).

---

# Page: System Architecture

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

# Page: Data Structures

# Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/storage/query_engine/operators/lambda_transform.hpp](src/core/storage/query_engine/operators/lambda_transform.hpp)
- [src/core/storage/sframe_data/sframe_constants.cpp](src/core/storage/sframe_data/sframe_constants.cpp)
- [src/core/storage/sframe_data/sframe_constants.hpp](src/core/storage/sframe_data/sframe_constants.hpp)
- [src/core/storage/sframe_interface/unity_sframe.cpp](src/core/storage/sframe_interface/unity_sframe.cpp)
- [src/core/storage/sframe_interface/unity_sframe.hpp](src/core/storage/sframe_interface/unity_sframe.hpp)
- [src/model_server/lib/api/unity_sframe_interface.hpp](src/model_server/lib/api/unity_sframe_interface.hpp)
- [src/python/turicreate/_cython/cy_sframe.pxd](src/python/turicreate/_cython/cy_sframe.pxd)
- [src/python/turicreate/_cython/cy_sframe.pyx](src/python/turicreate/_cython/cy_sframe.pyx)
- [src/python/turicreate/data_structures/__init__.py](src/python/turicreate/data_structures/__init__.py)
- [src/python/turicreate/data_structures/sarray.py](src/python/turicreate/data_structures/sarray.py)
- [src/python/turicreate/data_structures/serialization.py](src/python/turicreate/data_structures/serialization.py)
- [src/python/turicreate/data_structures/sframe.py](src/python/turicreate/data_structures/sframe.py)
- [src/python/turicreate/test/test_sarray.py](src/python/turicreate/test/test_sarray.py)
- [src/python/turicreate/test/test_sframe.py](src/python/turicreate/test/test_sframe.py)
- [src/visualization/client/Turi Create Visualization.xcodeproj/project.pbxproj](src/visualization/client/Turi Create Visualization.xcodeproj/project.pbxproj)

</details>



This page documents the core data structures in Turi Create - specifically SFrame and SArray - which form the foundation for efficient, scalable data manipulation. These data structures are designed to handle datasets that may be larger than available memory by utilizing disk-backed storage while providing an interface similar to pandas DataFrames and Series.

For information about neural network structures, see [Neural Network System](#2.2). For details about how data is persisted and loaded, see [Storage and I/O](#2.3).

## Data Structure Overview

Turi Create's data manipulation functionality is built on two primary data structures:

```mermaid
graph TD
    subgraph "Turi Create Data Structures"
        SFrame["SFrame<br/>Tabular data structure<br/>Collection of columns"]
        SArray["SArray<br/>Column data structure<br/>Homogeneous type"]
        SFrame --> SArray
    end

    subgraph "Design Principles"
        Scalable["Scalable to data<br/>larger than memory"]
        Immutable["Column immutability<br/>with mutable structure"]
        DiskBacked["Disk-backed storage"]
        TypeSafety["Type safety and<br/>homogeneous columns"]
    end

    SFrame -.-> Scalable
    SFrame -.-> Immutable
    SFrame -.-> DiskBacked
    SArray -.-> Scalable
    SArray -.-> TypeSafety
    SArray -.-> DiskBacked
```

Sources: [src/python/turicreate/data_structures/sframe.py:7-12](), [src/python/turicreate/data_structures/sarray.py:7-12]()

## SFrame

SFrame (Scalable Frame) is a tabular, column-mutable dataframe object that can handle big data by storing content on disk. It is the primary data container in Turi Create, conceptually similar to pandas DataFrame but designed for out-of-core processing.

```mermaid
classDiagram
    class SFrame {
        +__proxy__: UnitySFrameProxy
        +__init__(data, format)
        +column_names(): list
        +num_rows(): int
        +num_columns(): int
        +dtype(): list
        +head(n): SFrame
        +tail(n): SFrame
        +append(other): SFrame
        +add_column(data, name): void
        +select_column(name): SArray
        +select_columns(names): SFrame
        +drop_column(name): void
        +filter(condition): SFrame
        +groupby(key_columns, operations): SFrame
        +join(right, how, on): SFrame
        +sort(columns, ascending): SFrame
        +save(filename): void
    }

    class UnitySFrameProxy {
        +load_from_dataframe()
        +load_from_sframe_index()
        +load_from_csvs()
        +save()
        +save_reference()
        +transform()
        +materialize()
    }

    class unity_sframe {
        +construct_from_dataframe()
        +construct_from_sframe_index()
        +construct_from_csvs()
        +save_frame()
        +select_column()
        +add_column()
        +materialize()
    }

    SFrame --> UnitySFrameProxy: contains
    UnitySFrameProxy --> unity_sframe: wraps C++ implementation
```

Sources: [src/python/turicreate/data_structures/sframe.py:185-727](), [src/python/turicreate/_cython/cy_sframe.pyx:62-170](), [src/core/storage/sframe_interface/unity_sframe.hpp:52-65]()

### Key Characteristics

1. **Column-wise Storage**: Data is stored by column rather than by row, making it efficient for operations that access or modify entire columns.
2. **Disk-Backed**: Data is stored on disk, allowing SFrames to scale beyond memory limitations.
3. **Column Mutability**: While individual columns (SArrays) are immutable, the SFrame structure is mutable - columns can be added, removed, or replaced.
4. **Type Safety**: Each column must contain elements of the same type.

Sources: [src/python/turicreate/data_structures/sframe.py:187-193](), [src/core/storage/sframe_interface/unity_sframe.hpp:31-47]()

### Construction Methods

SFrames can be created from multiple sources:

```python
# From dictionary
sf = SFrame({'id':[1,2,3], 'val':['A','B','C']})

# From pandas DataFrame
import pandas as pd
df = pd.DataFrame({'col1': [1,2,3], 'col2': ['a','b','c']})
sf = SFrame(df)

# From CSV file
sf = SFrame.read_csv('data.csv')

# From existing SFrame directory
sf = SFrame('my_sframe_directory')
```

Sources: [src/python/turicreate/data_structures/sframe.py:731-838](), [src/python/turicreate/test/test_sframe.py:128-215]()

### SFrame Implementation Details

The Python SFrame class is a wrapper around a C++ implementation with a sophisticated storage architecture:

```mermaid
graph TD
    subgraph "Python Layer"
        PySFrame["SFrame"]
        PySArray["SArray"]
    end

    subgraph "C++ Proxy Layer"
        UnityProxy["UnitySFrameProxy"]
        SAProxy["UnitySArrayProxy"]
    end

    subgraph "C++ Implementation"
        UnitySFrame["unity_sframe"]
        UnitySArray["unity_sarray"]
        PlannerNode["query_eval::planner_node"]
    end

    subgraph "Storage Layer"
        SFrameImpl["sframe"]
        SArrayImpl["sarray"]
        QueryEngine["Query Engine"]
        BlockManager["Block Manager"]
        DiskStorage["Disk Storage"]
    end

    PySFrame --> UnityProxy
    PySArray --> SAProxy
    UnityProxy --> UnitySFrame
    SAProxy --> UnitySArray
    UnitySFrame --> PlannerNode
    UnitySFrame --> SFrameImpl
    UnitySArray --> SArrayImpl
    PlannerNode --> QueryEngine
    SFrameImpl --> BlockManager
    SArrayImpl --> BlockManager
    BlockManager --> DiskStorage
```

Sources: [src/python/turicreate/_cython/cy_sframe.pyx:39-47](), [src/core/storage/sframe_interface/unity_sframe.cpp:64-88](), [src/core/storage/sframe_interface/unity_sframe.hpp:52-186]()

The implementation includes:

1. **Lazy Evaluation**: Operations can be deferred until results are needed through the query planning system.
2. **Segmented Storage**: Data is split into multiple segments for parallel processing.
3. **Block-based I/O**: Data is read and written in blocks for efficiency.
4. **Caching**: Frequently accessed blocks can be cached in memory.

Sources: [src/core/storage/sframe_interface/unity_sframe.cpp:301-317](), [src/core/storage/sframe_data/sframe_constants.hpp:13-185]()

## SArray

SArray (Scalable Array) is an immutable, homogeneously typed array object that serves as the column structure within an SFrame. It can be used independently and provides functionality similar to pandas Series without indexing.

```mermaid
classDiagram
    class SArray {
        +__proxy__: UnitySArrayProxy
        +__init__(data, dtype)
        +dtype: type
        +size(): int
        +head(n): list
        +tail(n): list
        +apply(fn): SArray
        +filter(fn): SArray
        +astype(dtype): SArray
        +save(filename): void
        +append(other): SArray
        +to_numpy(): ndarray
    }

    class UnitySArrayProxy {
        +load_from_iterable()
        +load_from_const()
        +load_autodetect()
        +apply()
        +transform()
        +save()
    }

    class unity_sarray {
        +construct_from_vector()
        +construct_from_const()
        +construct_from_files()
        +apply()
        +transform()
        +save()
    }

    SArray --> UnitySArrayProxy: contains
    UnitySArrayProxy --> unity_sarray: wraps C++ implementation
```

Sources: [src/python/turicreate/data_structures/sarray.py:90-371](), [src/python/turicreate/_cython/cy_sarray.pyx]()

### Key Characteristics

1. **Immutability**: Once created, an SArray cannot be modified. Operations return new SArrays.
2. **Homogeneous Typing**: All elements in an SArray must be of the same type.
3. **Disk-Backed**: Like SFrames, SArrays are backed by persistent storage.
4. **Missing Value Support**: SArrays fully support None/NA values.
5. **Random Access**: Elements can be accessed by index, though this is not efficient for large arrays.

Sources: [src/python/turicreate/data_structures/sarray.py:92-98](), [src/python/turicreate/test/test_sarray.py:37-75]()

### Supported Types

SArrays support a wide range of element types:

| Type | Python Equivalent | Description |
|------|-------------------|-------------|
| int | int | Integer values |
| float | float | Floating point values |
| str | str | String values |
| list | list | Lists of arbitrary values |
| dict | dict | Dictionaries with string keys |
| array.array | array.array | Arrays of numeric values |
| datetime.datetime | datetime.datetime | Date and time values |
| Image | turicreate.Image | Image data structure |

Sources: [src/python/turicreate/data_structures/sarray.py:112-118](), [src/python/turicreate/test/test_sarray.py:128-163]()

### Construction Methods

SArrays can be created from multiple sources:

```python
# From list
sa = SArray([1, 2, 3, 4, 5])

# From numpy array
import numpy as np
sa = SArray(np.array([1, 2, 3, 4, 5]))

# From pandas Series
import pandas as pd
sa = SArray(pd.Series([1, 2, 3, 4, 5]))

# From range
sa = SArray(range(5))

# From constant value
sa = SArray.from_const(0, 5)  # Creates [0, 0, 0, 0, 0]
```

Sources: [src/python/turicreate/data_structures/sarray.py:395-504](), [src/python/turicreate/test/test_sarray.py:128-302]()

### Vectorized Operations

SArrays support vectorized operations similar to numpy arrays:

```python
sa1 = SArray([1, 2, 3])
sa2 = SArray([4, 5, 6])

# Arithmetic
sa3 = sa1 + sa2  # [5, 7, 9]
sa4 = sa1 * 2    # [2, 4, 6]

# Comparison
logical_filter = sa1 > 1  # [0, 1, 1]

# Filtering
filtered = sa1[sa1 > 1]  # [2, 3]
```

Sources: [src/python/turicreate/data_structures/sarray.py:222-247](), [src/python/turicreate/test/test_sarray.py:364-401]()

## Serialization and Storage

Both SFrame and SArray rely on disk-based storage to handle large datasets. The serialization system provides mechanisms to save and load these structures.

```mermaid
graph TD
    subgraph "SFrame/SArray Serialization"
        InMem["In-Memory Operations"]
        DiskOps["Disk Operations"]
        Save["save() / load_sframe()"]
        Export["export_csv() / read_csv()"]
        PickleSupport["Pickle Support<br/>(Python 3 only)"]
    end

    subgraph "Storage Implementation"
        FileFormat["SFrame File Format"]
        IndexFile[".frame_idx File"]
        SegmentFiles["Segment Files"]
        Metadata["Metadata"]
        DirArchive["Directory Archive"]
    end

    InMem --> Save
    InMem --> Export
    InMem --> PickleSupport
    Save --> DiskOps
    Export --> DiskOps
    PickleSupport --> DiskOps
    DiskOps --> FileFormat
    FileFormat --> IndexFile
    FileFormat --> SegmentFiles
    FileFormat --> Metadata
    IndexFile --> DirArchive
    SegmentFiles --> DirArchive
    Metadata --> DirArchive
```

Sources: [src/python/turicreate/data_structures/sframe.py:411-446](), [src/python/turicreate/data_structures/serialization.py:1-73](), [src/core/storage/sframe_interface/unity_sframe.cpp:319-344]()

### Key Storage Features

1. **Directory Format**: SFrames are saved as directories containing multiple files.
2. **Segmented Storage**: Data is split into segments for parallel processing.
3. **Lazy Loading**: Data is only loaded into memory when needed.
4. **Reference Saving**: SFrames can be saved as references to other SFrames to avoid data duplication.
5. **Pickle Support**: In Python 3, SFrames can be pickled with a serialization directory.

Sources: [src/python/turicreate/data_structures/serialization.py:8-55](), [src/python/turicreate/test/test_sframe.py:411-478]()

### Storage Constants

The SFrame storage system has several configurable constants that affect performance:

| Constant | Default Value | Description |
|----------|---------------|-------------|
| SFRAME_DEFAULT_NUM_SEGMENTS | 16 | Default number of segments for an SFrame |
| SFRAME_DEFAULT_BLOCK_SIZE | 64KB | Target size of each data block |
| SFRAME_MAX_BLOCKS_IN_CACHE | 32 | Maximum number of blocks cached in memory |
| SFRAME_FILE_HANDLE_POOL_SIZE | 128 | Number of file handles in the pool |
| SFRAME_WRITER_MAX_BUFFERED_CELLS | 32M | Maximum buffered cells during writes |

Sources: [src/core/storage/sframe_data/sframe_constants.hpp:13-185](), [src/core/storage/sframe_data/sframe_constants.cpp:13-39]()

## Integration with ML Toolkits

The SFrame and SArray data structures serve as the foundation for all machine learning toolkits in Turi Create:

```mermaid
graph LR
    subgraph "Data Structures"
        SFrame["SFrame"]
        SArray["SArray"]
    end

    subgraph "Machine Learning Toolkits"
        ComputerVision["Computer Vision<br/>Image Classification<br/>Object Detection"]
        TimeSeries["Time Series<br/>Activity Classification"]
        Audio["Audio Analysis<br/>Sound Classification"]
        RecommenderSystems["Recommender Systems"]
        TextAnalysis["Text Analysis"]
    end

    SFrame --> ComputerVision
    SFrame --> TimeSeries
    SFrame --> Audio
    SFrame --> RecommenderSystems
    SFrame --> TextAnalysis
    SArray --> ComputerVision
    SArray --> TimeSeries
    SArray --> Audio
```

Sources: [src/python/turicreate/data_structures/__init__.py:7-22]()

## Query Engine Architecture

SFrame and SArray operations are executed through a sophisticated query engine that enables lazy evaluation and optimization:

```mermaid
graph TD
    subgraph "Query Execution Flow"
        Operation["SFrame/SArray Operation"]
        PlannerNode["Planner Node Creation"]
        QueryPlan["Query Plan Construction"]
        Optimization["Plan Optimization"]
        Execution["Plan Execution"]
        Materialization["Result Materialization"]
    end

    subgraph "Operator Types"
        Project["Project (Column Selection)"]
        Filter["Filter (Row Selection)"]
        Transform["Transform (Apply Function)"]
        Join["Join (Combine SFrames)"]
        Aggregate["Aggregate (GroupBy)"]
    end

    Operation --> PlannerNode
    PlannerNode --> QueryPlan
    QueryPlan --> Optimization
    Optimization --> Execution
    Execution --> Materialization
    
    Project --> PlannerNode
    Filter --> PlannerNode
    Transform --> PlannerNode
    Join --> PlannerNode
    Aggregate --> PlannerNode
```

Sources: [src/core/storage/sframe_interface/unity_sframe.cpp:301-317](), [src/core/storage/query_engine/operators/lambda_transform.hpp:22-201]()

The query engine optimizes operations by:
1. **Operation Fusion**: Combining multiple operations to reduce intermediate results
2. **Lazy Evaluation**: Deferring computation until results are needed
3. **Parallelization**: Executing operations in parallel across segments
4. **Memory Management**: Efficiently managing memory for large datasets

Sources: [src/core/storage/sframe_interface/unity_sframe.cpp:301-317]()

## Summary

Turi Create's data structures provide an efficient foundation for working with large-scale data:

- **SFrame**: A scalable, column-oriented dataframe for tabular data
- **SArray**: A scalable, typed array for columnar data
- **Disk-Backed Storage**: Enables handling datasets larger than memory
- **Lazy Evaluation**: Optimizes execution through query planning
- **Seamless Integration**: Python interface with C++ backend for performance

These data structures enable all of Turi Create's machine learning capabilities while providing a user-friendly interface similar to familiar Python data structures like pandas DataFrames and NumPy arrays.

---

# Page: Neural Network System

# Neural Network System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/SetupCompiler.cmake](cmake/SetupCompiler.cmake)
- [src/ml/neural_net/CMakeLists.txt](src/ml/neural_net/CMakeLists.txt)
- [src/ml/neural_net/TCMLComputeDrawingClassifierDescriptor.h](src/ml/neural_net/TCMLComputeDrawingClassifierDescriptor.h)
- [src/ml/neural_net/TCMLComputeDrawingClassifierDescriptor.m](src/ml/neural_net/TCMLComputeDrawingClassifierDescriptor.m)
- [src/ml/neural_net/compute_context.cpp](src/ml/neural_net/compute_context.cpp)
- [src/ml/neural_net/compute_context.hpp](src/ml/neural_net/compute_context.hpp)
- [src/ml/neural_net/mlc_compute_context.mm](src/ml/neural_net/mlc_compute_context.mm)
- [src/ml/neural_net/mlc_dc_backend.hpp](src/ml/neural_net/mlc_dc_backend.hpp)
- [src/ml/neural_net/mlc_dc_backend.mm](src/ml/neural_net/mlc_dc_backend.mm)
- [src/ml/neural_net/mps_compute_context.hpp](src/ml/neural_net/mps_compute_context.hpp)
- [src/ml/neural_net/mps_compute_context.mm](src/ml/neural_net/mps_compute_context.mm)
- [src/ml/neural_net/tf_compute_context.cpp](src/ml/neural_net/tf_compute_context.cpp)
- [src/ml/neural_net/tf_compute_context.hpp](src/ml/neural_net/tf_compute_context.hpp)
- [src/python/turicreate/test/test_audio_functionality.py](src/python/turicreate/test/test_audio_functionality.py)
- [src/python/turicreate/toolkits/_image_feature_extractor.py](src/python/turicreate/toolkits/_image_feature_extractor.py)
- [src/python/turicreate/toolkits/_tf_utils.py](src/python/turicreate/toolkits/_tf_utils.py)
- [src/python/turicreate/toolkits/activity_classifier/_tf_model_architecture.py](src/python/turicreate/toolkits/activity_classifier/_tf_model_architecture.py)
- [src/python/turicreate/toolkits/drawing_classifier/_tf_drawing_classifier.py](src/python/turicreate/toolkits/drawing_classifier/_tf_drawing_classifier.py)
- [src/python/turicreate/toolkits/object_detector/_tf_image_augmenter.py](src/python/turicreate/toolkits/object_detector/_tf_image_augmenter.py)
- [src/python/turicreate/toolkits/object_detector/_tf_model_architecture.py](src/python/turicreate/toolkits/object_detector/_tf_model_architecture.py)
- [src/python/turicreate/toolkits/sound_classifier/_audio_feature_extractor.py](src/python/turicreate/toolkits/sound_classifier/_audio_feature_extractor.py)
- [src/python/turicreate/toolkits/sound_classifier/_tf_sound_classifier.py](src/python/turicreate/toolkits/sound_classifier/_tf_sound_classifier.py)
- [src/python/turicreate/toolkits/sound_classifier/sound_classifier.py](src/python/turicreate/toolkits/sound_classifier/sound_classifier.py)
- [src/python/turicreate/toolkits/style_transfer/_tf_model_architecture.py](src/python/turicreate/toolkits/style_transfer/_tf_model_architecture.py)
- [test/unity/toolkits/neural_net/neural_net_mocks.hpp](test/unity/toolkits/neural_net/neural_net_mocks.hpp)

</details>



This document describes the neural network framework within Turi Create, which provides a platform-agnostic interface for neural network training and inference across multiple hardware backends. It covers the core architecture, backend implementations, and how various machine learning models integrate with this system.

For information about specific machine learning models built on top of this framework, see [Machine Learning Toolkits](#4).

## Core Architecture

The neural network system in Turi Create is designed to abstract away hardware details while maximizing performance across different platforms. It provides a unified interface for creating and managing neural network models, while internally selecting the most appropriate hardware backend.

```mermaid
flowchart TD
    subgraph "Neural Network System"
        ComputeContext["compute_context"]
        ModelBackend["model_backend"]
        ImgAugmenter["image_augmenter"]
        
        subgraph "Hardware Backends"
            TF["tf_compute_context"]
            MPS["mps_compute_context"]
            MLC["mlc_compute_context"]
        end
        
        ComputeContext --> TF
        ComputeContext --> MPS
        ComputeContext --> MLC
        
        ComputeContext --> ModelBackend
        ComputeContext --> ImgAugmenter
    end
    
    subgraph "ML Models"
        OD["Object Detector"]
        AC["Activity Classifier"]
        ST["Style Transfer"]
        DC["Drawing Classifier"]
        SC["Sound Classifier"]
    end
    
    ModelBackend --> OD
    ModelBackend --> AC
    ModelBackend --> ST
    ModelBackend --> DC
    ModelBackend --> SC
```

The core architecture consists of three main abstractions:

1. **Compute Context**: Factory interface that creates model backends and data augmenters
2. **Model Backend**: Interface for neural network training and inference
3. **Image Augmenter**: Interface for image preprocessing and data augmentation

Sources: [src/ml/neural_net/compute_context.hpp:54-197](), [src/ml/neural_net/CMakeLists.txt:1-132]()

## Compute Context

The `compute_context` class serves as the entry point to the neural network system. It's responsible for:

1. Selecting the appropriate hardware backend based on platform and available resources
2. Creating neural network model backends
3. Creating image augmentation instances
4. Managing hardware resources

```mermaid
classDiagram
    class "compute_context" {
        +factory: function
        +registration: class
        +create(): compute_context
        +create_tf(): compute_context
        +create_mlc(): compute_context
        +memory_budget(): size_t
        +print_training_device_info()
        +create_object_detector()
        +create_activity_classifier()
        +create_style_transfer()
        +create_drawing_classifier()
        +create_image_augmenter()
    }
    
    class "tf_compute_context" {
        +tf_compute_context()
        +create_object_detector()
        +create_activity_classifier()
        +create_style_transfer()
        +create_drawing_classifier()
        +create_image_augmenter()
    }
    
    class "mps_compute_context" {
        -command_queue_: mps_command_queue
        +mps_compute_context()
        +create_object_detector()
        +create_activity_classifier()
        +create_style_transfer()
        +create_drawing_classifier()
        +create_image_augmenter()
    }
    
    class "mlc_compute_context" {
        -device_: MLCDevice
        +mlc_compute_context()
        +create_object_detector()
        +create_drawing_classifier()
    }
    
    compute_context <|-- tf_compute_context
    compute_context <|-- mps_compute_context
    compute_context <|-- mlc_compute_context
```

### Compute Context Selection

The system automatically selects the most appropriate backend based on platform and hardware availability:

1. **Priority-based selection**: Backends register themselves with a priority level
2. **Hardware detection**: Each backend checks for required hardware support
3. **Fallback mechanism**: If a higher-priority backend isn't available, falls back to the next available option

```mermaid
sequenceDiagram
    participant Application
    participant Registry as "compute_context::registry"
    participant TF as "tf_compute_context"
    participant MPS as "mps_compute_context"
    participant MLC as "mlc_compute_context"
    
    Application->>Registry: compute_context::create()
    Registry->>MLC: Try create (priority 0)
    alt MLCompute available (macOS 11+)
        MLC-->>Registry: Return MLCompute context
    else MLCompute not available
        Registry->>MPS: Try create (priority 1)
        alt Metal available (macOS)
            MPS-->>Registry: Return MPS context
        else Metal not available
            Registry->>TF: Try create (priority 2)
            TF-->>Registry: Return TensorFlow context
        end
    end
    Registry-->>Application: Return selected context
```

Sources: [src/ml/neural_net/compute_context.cpp:13-83](), [src/ml/neural_net/tf_compute_context.cpp:267-278](), [src/ml/neural_net/mps_compute_context.mm:44-48](), [src/ml/neural_net/mlc_compute_context.mm:36-40]()

### Backend Implementations

The neural network system includes three backend implementations:

1. **TensorFlow (tf_compute_context)**: Cross-platform backend using TensorFlow
2. **Metal Performance Shaders (mps_compute_context)**: Apple-specific backend for macOS/iOS using Metal
3. **ML Compute (mlc_compute_context)**: Newer Apple-specific backend for macOS 11+ and iOS 14+

Each backend implements the same interfaces but leverages different underlying frameworks for optimal performance on their respective platforms.

Sources: [src/ml/neural_net/tf_compute_context.hpp:23-54](), [src/ml/neural_net/mps_compute_context.hpp:25-68](), [src/ml/neural_net/mlc_compute_context.mm:26-40]()

## Model Backend

The `model_backend` interface provides a unified API for neural network training and inference, abstracting away the details of the underlying frameworks.

```mermaid
classDiagram
    class "model_backend" {
        +train(inputs): float_array_map
        +predict(inputs): float_array_map
        +export_weights(): float_array_map
        +set_learning_rate(lr)
    }
    
    class "tf_model_backend" {
        -model_: pybind11::object
        +train(inputs): float_array_map
        +predict(inputs): float_array_map
        +export_weights(): float_array_map
        +set_learning_rate(lr)
    }
    
    class "mps_cnn_module" {
        +train(inputs): float_array_map
        +predict(inputs): float_array_map
        +export_weights(): float_array_map
        +set_learning_rate(lr)
    }
    
    class "mlc_drawing_classifier_backend" {
        -training_graph_: MLCTrainingGraph
        -inference_graph_: MLCInferenceGraph
        -layer_weights_: mlc_layer_weights
        +train(inputs): float_array_map
        +predict(inputs): float_array_map
        +export_weights(): float_array_map
        +set_learning_rate(lr)
    }
    
    model_backend <|-- tf_model_backend
    model_backend <|-- mps_cnn_module
    model_backend <|-- mlc_drawing_classifier_backend
```

Key aspects of the model backend:

1. **Unified API**: All backends implement the same interface
2. **Data Exchange**: Uses `float_array_map` for passing data between C++ and the backend
3. **Weight Management**: Supports exporting and importing model weights
4. **Training Control**: Provides methods to control training parameters like learning rate

Sources: [src/ml/neural_net/tf_compute_context.cpp:94-196](), [src/ml/neural_net/model_backend.hpp](), [src/ml/neural_net/mlc_dc_backend.hpp:18-38]()

## TensorFlow Integration

The TensorFlow backend provides a bridge between Turi Create's C++ code and Python-based TensorFlow models.

```mermaid
flowchart TD
    subgraph "C++ Layer"
        TFTC["tf_compute_context"]
        TFMB["tf_model_backend"]
        TFTC -->|creates| TFMB
    end
    
    subgraph "Bridge Layer"
        Pybind["Pybind11 Bridge"]
        TFMB <-->|via Pybind11| Pybind
    end
    
    subgraph "Python Layer"
        TFPython["TensorFlow Python Models"]
        subgraph "Model Implementations"
            ODTF["ODTensorFlowModel"]
            ACTF["ActivityTensorFlowModel"]
            STTF["StyleTransferTensorFlowModel"]
            DCTF["DrawingClassifierTensorFlowModel"]
            SCTF["SoundClassifierTensorFlowModel"]
        end
        
        TFPython --> ODTF
        TFPython --> ACTF
        TFPython --> STTF
        TFPython --> DCTF
        TFPython --> SCTF
    end
    
    Pybind <-->|calls| TFPython
```

The integration is accomplished through several components:

1. **Pybind11 Bridge**: Used to pass data between C++ and Python
2. **Python Model Implementations**: Each model type has a corresponding Python class
3. **Data Conversion**: Handles conversion between Turi Create's data structures and TensorFlow tensors
4. **Method Dispatch**: Routes method calls from C++ to the appropriate Python model methods

Sources: [src/ml/neural_net/tf_compute_context.cpp:32-46](), [src/python/turicreate/toolkits/object_detector/_tf_model_architecture.py:23-658](), [src/python/turicreate/toolkits/drawing_classifier/_tf_drawing_classifier.py:22-266]()

## Model Training and Inference Flow

The model training and inference process follows a consistent pattern across all backend implementations:

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant CC as "compute_context"
    participant MB as "model_backend"
    participant BE as "Backend Implementation"
    
    %% Model creation
    App->>CC: create()
    CC->>CC: Select appropriate backend
    App->>CC: create_model()
    CC->>MB: Create backend-specific model
    
    %% Training
    App->>MB: train(inputs)
    MB->>BE: Convert data to backend format
    BE->>BE: Execute training
    BE->>MB: Return results
    MB->>App: Return formatted results
    
    %% Inference
    App->>MB: predict(inputs)
    MB->>BE: Convert data to backend format
    BE->>BE: Execute inference
    BE->>MB: Return predictions
    MB->>App: Return formatted predictions
    
    %% Export
    App->>MB: export_weights()
    MB->>BE: Extract model weights
    BE->>MB: Return weights in standard format
    MB->>App: Return exportable weights
```

Key aspects of the flow:

1. **Context Selection**: The application selects the appropriate compute context
2. **Model Creation**: The compute context creates the appropriate model backend
3. **Data Conversion**: Input data is converted to the backend's native format
4. **Execution**: The backend performs the requested operation
5. **Result Conversion**: Results are converted back to Turi Create's format

Sources: [src/ml/neural_net/tf_compute_context.cpp:112-196](), [src/python/turicreate/toolkits/drawing_classifier/_tf_drawing_classifier.py:134-221]()

## Neural Network Models

The neural network system supports multiple model types, each with specialized implementations.

### Object Detector

The object detector model uses a tiny YOLO architecture for detecting objects in images.

```mermaid
flowchart TD
    subgraph "Object Detector Architecture"
        Input["Input Image"]
        Conv1["Conv + BatchNorm + ReLU"]
        Pool1["MaxPool"]
        Conv2["Conv + BatchNorm + ReLU"]
        Pool2["MaxPool"]
        Conv3["Conv + BatchNorm + ReLU"]
        Pool3["MaxPool"]
        Conv4["Conv + BatchNorm + ReLU"]
        Pool4["MaxPool"]
        Conv5["Conv + BatchNorm + ReLU"]
        Pool5["MaxPool"]
        Conv6["Conv + BatchNorm + ReLU"]
        Pool6["MaxPool"]
        Conv7["Conv + BatchNorm + ReLU"]
        Pool7["MaxPool"]
        Conv8["Conv + BatchNorm + ReLU"]
        Output["Detection Grid"]
        
        Input --> Conv1
        Conv1 --> Pool1
        Pool1 --> Conv2
        Conv2 --> Pool2
        Pool2 --> Conv3
        Conv3 --> Pool3
        Pool3 --> Conv4
        Conv4 --> Pool4
        Pool4 --> Conv5
        Conv5 --> Pool5
        Pool5 --> Conv6
        Conv6 --> Pool6
        Pool6 --> Conv7
        Conv7 --> Pool7
        Pool7 --> Conv8
        Conv8 --> Output
    end
```

Sources: [src/python/turicreate/toolkits/object_detector/_tf_model_architecture.py:76-378](), [src/ml/neural_net/tf_compute_context.cpp:314-328]()

### Activity Classifier

The activity classifier uses a combination of CNN and LSTM layers to classify time series data, such as sensor readings from mobile devices.

```mermaid
flowchart TD
    subgraph "Activity Classifier Architecture"
        Input["Input Time Series"]
        Conv["Conv1D (stride=prediction_window)"]
        Dropout1["Dropout (0.2)"]
        LSTM["LSTM (units=200)"]
        Dense["Dense (units=128)"]
        BatchNorm["Batch Normalization"]
        ReLU["ReLU"]
        Dropout2["Dropout (0.5)"]
        Output["Dense + Softmax"]
        
        Input --> Conv
        Conv --> Dropout1
        Dropout1 --> LSTM
        LSTM --> Dense
        Dense --> BatchNorm
        BatchNorm --> ReLU
        ReLU --> Dropout2
        Dropout2 --> Output
    end
```

Sources: [src/python/turicreate/toolkits/activity_classifier/_tf_model_architecture.py:28-316](), [src/ml/neural_net/tf_compute_context.cpp:330-347]()

### Drawing Classifier

The drawing classifier uses a CNN architecture to classify hand-drawn sketches.

```mermaid
flowchart TD
    subgraph "Drawing Classifier Architecture"
        Input["Input Drawing (28x28x1)"]
        Conv1["Conv + ReLU + MaxPool"]
        Conv2["Conv + ReLU + MaxPool"]
        Conv3["Conv + ReLU + MaxPool"]
        Flatten["Flatten"]
        Dense1["Dense + ReLU"]
        Dense2["Dense + Softmax"]
        Output["Class Probabilities"]
        
        Input --> Conv1
        Conv1 --> Conv2
        Conv2 --> Conv3
        Conv3 --> Flatten
        Flatten --> Dense1
        Dense1 --> Dense2
        Dense2 --> Output
    end
```

Sources: [src/python/turicreate/toolkits/drawing_classifier/_tf_drawing_classifier.py:22-266](), [src/ml/neural_net/tf_compute_context.cpp:394-407]()

### Sound Classifier

The sound classifier uses a combination of VGGish for audio feature extraction and a customizable neural network for classification.

```mermaid
flowchart TD
    subgraph "Sound Classifier Architecture"
        Input["Input Audio"]
        VGGish["VGGish Feature Extractor"]
        Features["Deep Audio Features"]
        subgraph "Custom Neural Network"
            Dense1["Dense + ReLU"]
            Dense2["Dense + ReLU"]
            DenseN["..."]
            Output["Dense + Softmax"]
        end
        
        Input --> VGGish
        VGGish --> Features
        Features --> Dense1
        Dense1 --> Dense2
        Dense2 --> DenseN
        DenseN --> Output
    end
```

Sources: [src/python/turicreate/toolkits/sound_classifier/sound_classifier.py:234-498](), [src/python/turicreate/toolkits/sound_classifier/_tf_sound_classifier.py:23-221]()

## Data Processing and Augmentation

The neural network system includes components for data preprocessing and augmentation, particularly for image data.

### Image Augmentation

Image augmentation enhances the training dataset by applying transformations to input images:

```mermaid
flowchart TD
    subgraph "Image Augmentation Pipeline"
        Input["Input Image"]
        Crop["Random Crop"]
        Pad["Random Padding"]
        Flip["Horizontal Flip"]
        ColorAug["Color Augmentation"]
        HueAug["Hue Adjustment"]
        Resize["Resize to Target Size"]
        Output["Augmented Image"]
        
        Input --> Crop
        Crop --> Pad
        Pad --> Flip
        Flip --> ColorAug
        ColorAug --> HueAug
        HueAug --> Resize
        Resize --> Output
    end
```

The system supports multiple backend implementations for image augmentation:

1. **TensorFlow-based**: Uses TensorFlow operations for augmentation
2. **Metal-based**: Uses Core Image for GPU-accelerated augmentation on Apple platforms

Sources: [src/python/turicreate/toolkits/object_detector/_tf_image_augmenter.py:26-573](), [src/ml/neural_net/tf_compute_context.cpp:198-265]()

### Audio Processing

For audio models, the system includes specialized preprocessing:

1. **Resampling**: Converts audio to a standard sample rate
2. **Feature Extraction**: Extracts spectrogram-based features using VGGish
3. **Batching**: Organizes processed features into training batches

Sources: [src/python/turicreate/toolkits/sound_classifier/_audio_feature_extractor.py:29-196]()

## Integration with Python API

The neural network system is designed to be used seamlessly from Turi Create's Python API. This integration is accomplished through:

1. **Pybind11 Binding**: Exposes C++ functionality to Python
2. **Data Conversion**: Handles conversion between Python and C++ data structures
3. **Model Creation Factories**: Python functions that create and configure neural network models
4. **Result Processing**: Converts model outputs to Python-friendly formats

```mermaid
flowchart TD
    subgraph "Python API"
        PythonAPI["Toolkit Functions (create, train, etc.)"]
        ModelClass["Python Model Class"]
    end
    
    subgraph "C++ Backend"
        NNSystem["Neural Network System"]
        ComputeContext["compute_context"]
        ModelBackend["model_backend"]
    end
    
    PythonAPI -->|creates| ModelClass
    ModelClass -->|calls| NNSystem
    NNSystem -->|factory| ComputeContext
    ComputeContext -->|creates| ModelBackend
    ModelBackend -->|results| ModelClass
```

Sources: [src/ml/neural_net/tf_compute_context.cpp:65-91](), [src/python/turicreate/toolkits/sound_classifier/sound_classifier.py:234-498]()

## System Requirements and Fallbacks

The neural network system automatically adapts to the available hardware:

1. **GPU Acceleration**: Uses GPU when available (Metal on Apple platforms, CUDA with TensorFlow)
2. **CPU Fallback**: Falls back to CPU when GPU is unavailable
3. **Platform-Specific Optimization**: Selects the optimal backend for each platform
4. **Memory Management**: Adjusts batch sizes based on available memory

Sources: [src/ml/neural_net/tf_compute_context.cpp:290-311](), [src/ml/neural_net/mps_compute_context.mm:95-102](), [src/ml/neural_net/compute_context.cpp:47-83]()

---

# Page: Storage and I/O

# Storage and I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/globals/globals.hpp](src/core/globals/globals.hpp)
- [src/core/storage/fileio/fileio_constants.cpp](src/core/storage/fileio/fileio_constants.cpp)
- [src/core/storage/fileio/fileio_constants.hpp](src/core/storage/fileio/fileio_constants.hpp)
- [src/core/storage/fileio/general_fstream.hpp](src/core/storage/fileio/general_fstream.hpp)
- [src/core/storage/fileio/get_s3_endpoint.cpp](src/core/storage/fileio/get_s3_endpoint.cpp)
- [src/core/storage/fileio/get_s3_endpoint.hpp](src/core/storage/fileio/get_s3_endpoint.hpp)
- [src/core/storage/fileio/s3_api.cpp](src/core/storage/fileio/s3_api.cpp)
- [src/core/storage/fileio/s3_api.hpp](src/core/storage/fileio/s3_api.hpp)
- [src/core/storage/fileio/temp_files.cpp](src/core/storage/fileio/temp_files.cpp)
- [src/core/storage/query_engine/operators/lambda_transform.hpp](src/core/storage/query_engine/operators/lambda_transform.hpp)
- [src/core/storage/sframe_data/sframe_constants.cpp](src/core/storage/sframe_data/sframe_constants.cpp)
- [src/core/storage/sframe_data/sframe_constants.hpp](src/core/storage/sframe_data/sframe_constants.hpp)
- [src/core/storage/sframe_interface/unity_sframe.cpp](src/core/storage/sframe_interface/unity_sframe.cpp)
- [src/core/storage/sframe_interface/unity_sframe.hpp](src/core/storage/sframe_interface/unity_sframe.hpp)
- [src/model_server/lib/api/unity_sframe_interface.hpp](src/model_server/lib/api/unity_sframe_interface.hpp)
- [src/python/turicreate/_cython/cy_sframe.pxd](src/python/turicreate/_cython/cy_sframe.pxd)
- [src/python/turicreate/_cython/cy_sframe.pyx](src/python/turicreate/_cython/cy_sframe.pyx)
- [src/python/turicreate/data_structures/__init__.py](src/python/turicreate/data_structures/__init__.py)
- [src/python/turicreate/data_structures/sarray.py](src/python/turicreate/data_structures/sarray.py)
- [src/python/turicreate/data_structures/serialization.py](src/python/turicreate/data_structures/serialization.py)
- [src/python/turicreate/data_structures/sframe.py](src/python/turicreate/data_structures/sframe.py)
- [src/python/turicreate/test/test_sarray.py](src/python/turicreate/test/test_sarray.py)
- [src/python/turicreate/test/test_sframe.py](src/python/turicreate/test/test_sframe.py)
- [src/visualization/client/Turi Create Visualization.xcodeproj/project.pbxproj](src/visualization/client/Turi Create Visualization.xcodeproj/project.pbxproj)
- [test/fileio/CMakeLists.txt](test/fileio/CMakeLists.txt)
- [test/fileio/s3_filesys_test.cpp](test/fileio/s3_filesys_test.cpp)
- [test/fileio/sanitize_url_test.cxx](test/fileio/sanitize_url_test.cxx)

</details>



This document describes the storage and I/O system of Turi Create, which provides the foundation for scalable data structures such as SFrame and SArray. The system enables reading from and writing to various storage locations (local, S3, HDFS), supports different file formats (CSV, JSON, binary), and implements caching and optimization strategies for handling large datasets efficiently.

For information about using data structures in machine learning workflows, see [Machine Learning Toolkits](#4).

## Architecture Overview

The storage and I/O system in Turi Create follows a layered design pattern that separates the Python API from the low-level implementation details.

```mermaid
graph TD
    subgraph "User Interface Layer"
        PythonAPI["Python API (SFrame/SArray)"]
    end
    
    subgraph "Bridging Layer"
        CythonBridge["Cython Bridge (cy_sframe/cy_sarray)"]
    end
    
    subgraph "Core Implementation Layer"
        CPPAPI["C++ API (unity_sframe/unity_sarray)"]
        CoreIO["Core I/O (general_fstream)"]
    end
    
    subgraph "Storage Layer"
        Cache["Cache System"]
        Storage["Storage Backends"]
    end
    
    PythonAPI --> CythonBridge
    CythonBridge --> CPPAPI
    CPPAPI --> CoreIO
    CoreIO --> Cache
    Cache --> Storage
    
    class PythonAPI,CythonBridge,CPPAPI,CoreIO,Cache,Storage nodejs
```

Sources: [src/python/turicreate/data_structures/sframe.py](). [src/python/turicreate/_cython/cy_sframe.pyx](). [src/core/storage/sframe_interface/unity_sframe.cpp](). [src/core/storage/fileio/general_fstream.hpp]().

## Data Structures and Storage Formats

Turi Create provides two primary scalable data structures:

1. **SFrame** - A scalable, tabular data structure similar to pandas DataFrame but designed for out-of-core processing. Data is stored column-wise and can exceed available memory.

2. **SArray** - A scalable, homogeneous array that forms the building blocks of SFrame columns.

Both structures are stored in a directory-based format with index files that serve as entry points:

```mermaid
graph TD
    subgraph "SFrame Storage Format"
        FrameDir["Directory"]
        FrameIdx[".frame_idx file"]
        ColumnData["Column Data Files"]
        Metadata["Metadata"]
    end
    
    FrameDir --> FrameIdx
    FrameDir --> ColumnData
    FrameDir --> Metadata
    
    subgraph "SArray Storage Format"
        ArrayDir["Directory"]
        SIdx[".sidx file"]
        SegmentFiles["Segment Files"]
        ArrayMetadata["Metadata"]
    end
    
    ArrayDir --> SIdx
    ArrayDir --> SegmentFiles
    ArrayDir --> ArrayMetadata
    
    class FrameDir,FrameIdx,ColumnData,Metadata,ArrayDir,SIdx,SegmentFiles,ArrayMetadata nodejs
```

Sources: [src/core/storage/sframe_interface/unity_sframe.cpp:319-344](). [src/python/turicreate/data_structures/sframe.py:515-520]().

### Supported File Formats

Turi Create supports reading from and writing to several file formats:

| Format | Read | Write | Description |
|--------|------|-------|-------------|
| CSV | ✓ | ✓ | Comma-Separated Values format |
| TSV | ✓ | ✓ | Tab-Separated Values format |
| JSON | ✓ | ✓ | JavaScript Object Notation format |
| SFrame binary | ✓ | ✓ | Native binary format for efficient storage |

Sources: [src/python/turicreate/data_structures/sframe.py:226-251](). [src/python/turicreate/data_structures/sframe.py:486-496](), [src/python/turicreate/test/test_sframe.py:479-643]().

## Storage Backends and I/O Operations

Turi Create supports multiple storage backends, allowing data to be read from and written to various locations:

```mermaid
graph LR
    IO["I/O System"]
    
    subgraph "Storage Backends"
        Local["Local File System"]
        S3["Amazon S3"]
        HDFS["Hadoop Distributed File System"]
        HTTP["HTTP/HTTPS URLs"]
    end
    
    IO --> Local
    IO --> S3
    IO --> HDFS
    IO --> HTTP
    
    class IO,Local,S3,HDFS,HTTP nodejs
```

Sources: [src/core/storage/fileio/general_fstream.hpp](). [src/core/storage/fileio/fileio_constants.hpp]().

### Reading and Writing Operations

The SFrame and SArray classes provide methods for reading from and writing to different file formats and locations:

```mermaid
graph TD
    subgraph "Reading Operations"
        ReadCSV["SFrame.read_csv()"]
        ReadJSON["SFrame.read_json()"]
        LoadSFrame["load_sframe()"]
    end
    
    subgraph "Writing Operations"
        Save["SFrame.save()"]
        ExportCSV["SFrame.export_csv()"]
        ExportJSON["SFrame.export_json()"]
    end
    
    ReadCSV --> Parser["Parsing System"]
    ReadJSON --> Parser
    Parser --> Cache["Cache System"]
    Cache --> SFrame["SFrame Creation"]
    
    SFrame --> Serializer["Serialization System"]
    Serializer --> Save
    Serializer --> ExportCSV
    Serializer --> ExportJSON
    
    class ReadCSV,ReadJSON,LoadSFrame,Save,ExportCSV,ExportJSON,Parser,Cache,SFrame,Serializer nodejs
```

Sources: [src/python/turicreate/data_structures/sframe.py:883-981](). [src/python/turicreate/data_structures/sframe.py:479-643]().

## S3 Integration

Turi Create provides built-in support for Amazon S3, allowing users to directly read from and write to S3 buckets.

```mermaid
graph TD
    subgraph "S3 Integration"
        SFrameOps["SFrame I/O Operations"]
        S3API["S3 API"]
        S3Client["AWS S3 Client"]
        S3Storage["Amazon S3 Storage"]
    end
    
    SFrameOps --> S3API
    S3API --> S3Client
    S3Client --> S3Storage
    
    S3URL["S3 URL Parser"] --> S3API
    Config["Configuration (S3_ENDPOINT, S3_REGION)"] --> S3Client
    
    class SFrameOps,S3API,S3Client,S3Storage,S3URL,Config nodejs
```

### S3 URL Format

S3 URLs in Turi Create follow this format:
```
s3://[access_key_id]:[secret_key]:[endpoint/][bucket]/[object_name]
```

The S3 API provides functions for operations like:
- Listing objects
- Checking if directories exist
- Deleting objects
- Uploading and downloading files

Environment variables can customize the S3 connection:
- `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` for authentication
- `TURI_S3_REGION` for specifying the S3 region
- `TURI_S3_ENDPOINT` for specifying a custom S3 endpoint

Sources: [src/core/storage/fileio/s3_api.cpp:213-352](). [src/core/storage/fileio/s3_api.hpp:20-91](). [src/core/storage/fileio/get_s3_endpoint.cpp]().

## Caching and Memory Management

Turi Create implements a multi-layered caching system to optimize I/O operations, especially when working with large datasets:

```mermaid
graph TD
    subgraph "Caching System"
        BlockCache["Block Cache"]
        FileCache["File Cache"]
        DownloadCache["File Download Cache"]
    end
    
    subgraph "Memory Management"
        MemParams["Memory Parameters"]
        BufferSizes["Buffer Sizes"]
    end
    
    IO["I/O Operations"] --> BlockCache
    BlockCache --> FileCache
    FileCache --> DownloadCache
    DownloadCache --> Storage["Storage Backends"]
    
    MemParams --> BlockCache
    MemParams --> FileCache
    MemParams --> DownloadCache
    BufferSizes --> IO
    
    class BlockCache,FileCache,DownloadCache,MemParams,BufferSizes,IO,Storage nodejs
```

Key configuration parameters include:
- `FILEIO_MAXIMUM_CACHE_CAPACITY_PER_FILE`: Maximum memory per cached file
- `FILEIO_MAXIMUM_CACHE_CAPACITY`: Total memory for all cached files
- `FILEIO_READER_BUFFER_SIZE`: Buffer size for reading operations
- `FILEIO_WRITER_BUFFER_SIZE`: Buffer size for writing operations

These parameters can be adjusted to optimize performance based on available system resources.

Sources: [src/core/storage/fileio/fileio_constants.cpp:125-128](). [src/core/storage/fileio/fileio_constants.hpp:55-80]().

## Serialization

Turi Create provides a serialization mechanism for SFrames and SArrays, allowing them to be pickled and unpickled in Python:

```mermaid
sequenceDiagram
    participant User as User Code
    participant Serial as Serialization System
    participant SFrame as SFrame
    participant Storage as Storage System
    
    User->>Serial: enable_sframe_serialization("dir")
    Serial->>User: Confirm enabled
    
    User->>Serial: pickle(sframe)
    Serial->>SFrame: Get data
    SFrame->>Serial: Return data
    Serial->>Storage: Save to directory
    Storage->>Serial: Confirm saved
    Serial->>User: Return pickle reference
    
    User->>Serial: unpickle(reference)
    Serial->>Storage: Load from directory
    Storage->>Serial: Return data
    Serial->>SFrame: Construct SFrame
    SFrame->>User: Return SFrame object
```

The serialization process works by:
1. Enabling serialization with a specific directory
2. When pickling, saving a copy of the SFrame/SArray in the directory
3. Storing a reference handle in the pickle
4. When unpickling, using the reference to locate and load the data

Note that pickle files don't contain the actual data - both the directory contents and the pickle are required for deserialization.

Sources: [src/python/turicreate/data_structures/serialization.py:14-73](). [src/python/turicreate/test/test_sframe.py:646-666]().

## Data Flow for I/O Operations

The following diagram illustrates the flow of data during read and write operations:

```mermaid
sequenceDiagram
    participant User as User Code
    participant SFrame as SFrame/SArray
    participant IO as I/O Subsystem
    participant Cache as Cache System
    participant Storage as Storage Backend
    
    note over User,Storage: Read Operation Flow
    User->>SFrame: read_csv("data.csv")
    SFrame->>IO: Request data
    IO->>Cache: Check cache
    alt Data in cache
        Cache->>IO: Return cached data
    else Data not in cache
        IO->>Storage: Fetch data
        Storage->>IO: Return data
        IO->>Cache: Cache data
    end
    IO->>SFrame: Process and convert data
    SFrame->>User: Return SFrame/SArray
    
    note over User,Storage: Write Operation Flow
    User->>SFrame: save("output")
    SFrame->>IO: Prepare data for saving
    IO->>Storage: Write data
    Storage->>IO: Confirm write
    IO->>SFrame: Confirm save
    SFrame->>User: Confirm operation
```

Sources: [src/python/turicreate/data_structures/sframe.py:412-446](). [src/core/storage/sframe_interface/unity_sframe.cpp:99-146]().

## Weak References

Turi Create supports a concept of "weak references" for SFrames, allowing an SFrame to reference another without copying the data. This is useful for:

- Efficient data sharing between components
- Reducing memory and storage footprint
- Optimizing operations on subsets of data

The `save_frame_reference` method creates these weak references, which can be used later to load the SFrame without duplicating the underlying data.

Sources: [src/python/turicreate/test/test_sframe.py:448-477](). [src/core/storage/sframe_interface/unity_sframe.cpp:333-344]().

## Conclusion

The Storage and I/O system in Turi Create provides a robust foundation for working with large-scale data. Its layered architecture, support for multiple storage backends and file formats, efficient caching, and serialization capabilities make it well-suited for data science and machine learning tasks that require processing data that may not fit in memory.

The system is designed to be transparent to users while offering flexibility and performance, allowing developers to focus on their analysis and models rather than worrying about the complexities of data storage and retrieval.

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-tidy](.clang-tidy)
- [.gitlab-ci.yml](.gitlab-ci.yml)
- [BUILD.md](BUILD.md)
- [CMakeLists.txt](CMakeLists.txt)
- [configure](configure)
- [scripts/Dockerfile-CentOS-6](scripts/Dockerfile-CentOS-6)
- [scripts/Dockerfile-Ubuntu-14.04](scripts/Dockerfile-Ubuntu-14.04)
- [scripts/Dockerfile-Ubuntu-18.04](scripts/Dockerfile-Ubuntu-18.04)
- [scripts/create_docker_images.sh](scripts/create_docker_images.sh)
- [scripts/get_docker_image.sh](scripts/get_docker_image.sh)
- [scripts/install_python_toolchain.sh](scripts/install_python_toolchain.sh)
- [scripts/make_wheel.sh](scripts/make_wheel.sh)
- [scripts/requirements-minimal.txt](scripts/requirements-minimal.txt)
- [scripts/requirements.txt](scripts/requirements.txt)
- [scripts/test_wheel.sh](scripts/test_wheel.sh)
- [src/.clang-tidy](src/.clang-tidy)
- [src/external/.clang-tidy](src/external/.clang-tidy)
- [src/external/coremltools_wrap/CMakeLists.txt](src/external/coremltools_wrap/CMakeLists.txt)
- [src/model_server/lib/version_number.hpp](src/model_server/lib/version_number.hpp)
- [src/python/setup.py](src/python/setup.py)
- [src/python/turicreate/version_info.py](src/python/turicreate/version_info.py)
- [src/visualization/CMakeLists.txt](src/visualization/CMakeLists.txt)
- [test/CMakeLists.txt](test/CMakeLists.txt)

</details>



This document describes the Turi Create build system, which is responsible for compiling source code, generating Python bindings, and packaging the project into Python wheels. The build system supports multiple platforms (macOS, Linux, Windows) and Python versions (2.7, 3.5-3.9) while providing both debug and release configurations.

For information about using the built packages, see [Overview](#1).

## Build System Architecture

The Turi Create build system utilizes CMake for C++ compilation configuration, Python's setuptools for packaging, and custom scripts for orchestration. Below is a high-level view of the system components and their relationships:

```mermaid
flowchart TD
    subgraph "Configuration Layer"
        ConfigureScript["configure script"]
        CMakeListsFile["CMakeLists.txt"]
        BuildOptions["Build options (--with-python, etc.)"]
    end

    subgraph "Compilation Layer"
        CMakeBuild["CMake build process"]
        CppCompilation["C++ compilation"]
        PythonBindings["Python bindings generation"]
    end

    subgraph "Packaging Layer"
        MakeWheelScript["make_wheel.sh"]
        SetupPy["setup.py"]
        PackageWheel["package_wheel()"]
    end

    subgraph "Testing Layer"
        TestWheelScript["test_wheel.sh"]
        CppTests["run_cpp_tests.py"]
        PyTests["Python unit tests"]
    end

    ConfigureScript -- "processes" --> BuildOptions
    BuildOptions -- "configures" --> CMakeListsFile
    CMakeListsFile -- "generates" --> CMakeBuild
    CMakeBuild -- "performs" --> CppCompilation
    CppCompilation -- "enables" --> PythonBindings
    PythonBindings -- "used by" --> MakeWheelScript
    MakeWheelScript -- "invokes" --> SetupPy
    SetupPy -- "calls" --> PackageWheel
    PackageWheel -- "produces wheel for" --> TestWheelScript
    TestWheelScript -- "runs" --> CppTests
    TestWheelScript -- "runs" --> PyTests
```

Sources: [configure:1-476](), [CMakeLists.txt:1-547](), [scripts/make_wheel.sh:1-434](), [src/python/setup.py:1-258]()

## Build Configuration

### Configure Script

The `configure` script is the primary entry point for setting up the build environment. It:

1. Parses command-line options to customize the build
2. Detects and configures compilers and CMake
3. Sets up the build directory structure
4. Generates CMake configuration files

```mermaid
flowchart LR
    subgraph "configure"
        ParseOptions["Parse command-line options"]
        DetectCompilers["find_compiler.sh"]
        DetectCMake["find_cmake.sh"]
        SetupBuildDirs["mkdir debug/release"]
        RunCMake["Execute cmake with flags"]
    end

    ParseOptions --> DetectCompilers
    DetectCompilers --> DetectCMake
    DetectCMake --> SetupBuildDirs
    SetupBuildDirs --> RunCMake
```

Sources: [configure:15-95](), [configure:129-475]()

### Key Configuration Options

| Option | Description | Default |
|--------|-------------|---------|
| `--with-python` / `--no-python` | Build Python components | Enabled |
| `--with-visualization` / `--no-visualization` | Build visualization client | Enabled |
| `--with-remotefs` / `--no-remotefs` | Include remote file access | Enabled |
| `--release-opt-for-size` | Optimize release build for size | Disabled |
| `--debug-opt-for-size` | Optimize debug build for size | Disabled |
| `--builder=[make/xcode/ninja]` | Build system generator | make |
| `--arch=[architecture]` | Target architecture | Platform default |
| `--target=[platform]` | Target platform | Platform default |

Sources: [configure:174-246]()

### CMake Configuration

The CMakeLists.txt file configures the C++ build environment with:

- Compiler flags and options
- Dependencies management
- Build targets definition
- Platform-specific settings

```bash
# Typical workflow
./configure --with-python --builder=ninja
cd debug
ninja
```

Sources: [CMakeLists.txt:1-547]()

## Build Process

The build process is orchestrated by the `make_wheel.sh` script, which executes the following steps:

```mermaid
flowchart TD
    BuildSource["build_source()"]
    RunTests["unit_test(), cpp_test()"]
    SetVersion["set_build_number(), set_git_SHA()"]
    PackageWheel["package_wheel()"]
    
    BuildSource --> RunTests
    RunTests --> SetVersion
    SetVersion --> PackageWheel
    
    subgraph "package_wheel()"
        MacPatchRpath["mac_patch_rpath()"]
        StripBinaries["strip binary files"]
        BuildFullWheel["package_wheel_helper(0)"]
        BuildMinimalWheel["package_wheel_helper(1)"]
    end
    
    PackageWheel --> MacPatchRpath
    MacPatchRpath --> StripBinaries
    StripBinaries --> BuildFullWheel
    BuildFullWheel --> BuildMinimalWheel
```

Sources: [scripts/make_wheel.sh:180-396]()

### Building the Source

The `build_source()` function compiles the C++ code using the configured CMake build:

```bash
cd ${WORKSPACE}/${build_type}/src
make -j${NUM_PROCS}
```

It also builds the test directory if tests are enabled.

Sources: [scripts/make_wheel.sh:180-206]()

### Packaging the Wheel

The `package_wheel()` function handles packaging the Python wheel:

1. For macOS, patches RPaths using `mac_patch_rpath()`
2. For Linux, strips binaries to reduce size
3. Builds both full and minimal wheels using `package_wheel_helper()`
4. Runs a smoke test to verify the wheel works
5. Moves the wheels to the target directory

Sources: [scripts/make_wheel.sh:272-396]()

## Docker Build Environment

For Linux builds, Docker containers provide consistent environments across distributions:

```mermaid
flowchart TD
    MakeWheelDocker["make_wheel.sh --docker-python*"]
    CreateImages["create_docker_images.sh"]
    
    subgraph "Docker Images"
        CentOS6["TC_BUILD_IMAGE_CENTOS_6 (building)"]
        Ubuntu1404["TC_BUILD_IMAGE_1404 (testing 2.7, 3.5)"]
        Ubuntu1804["TC_BUILD_IMAGE_1804 (testing 3.6-3.9)"]
    end
    
    TestWheelDocker["test_wheel.sh --docker-python*"]
    
    MakeWheelDocker --> CreateImages
    CreateImages --> CentOS6
    CreateImages --> Ubuntu1404
    CreateImages --> Ubuntu1804
    
    CentOS6 -- "builds wheel" --> TestWheelDocker
    TestWheelDocker -- "tests on" --> Ubuntu1404
    TestWheelDocker -- "tests on" --> Ubuntu1804
```

Sources: [scripts/make_wheel.sh:100-158](), [scripts/create_docker_images.sh:1-69]()

### CentOS 6 Build Environment

The CentOS 6 Docker image (`Dockerfile-CentOS-6`) is specifically designed for building wheels with maximum compatibility:

- Uses GCC 4.8.5 runtime for GLIBCXX compatibility
- Includes Clang 8.0.0 for modern compiler features
- Has Python 2.7, 3.5-3.9 built from source
- Includes all dependencies needed for building

Sources: [scripts/Dockerfile-CentOS-6:1-231]()

### Ubuntu Test Environments

- `Dockerfile-Ubuntu-14.04`: For testing Python 2.7 and 3.5
- `Dockerfile-Ubuntu-18.04`: For testing Python 3.6-3.9

Sources: [scripts/Dockerfile-Ubuntu-14.04:1-27](), [scripts/Dockerfile-Ubuntu-18.04:1-45]()

## CI/CD Pipeline

The GitLab CI pipeline (defined in `.gitlab-ci.yml`) automates building and testing across platforms and Python versions:

```mermaid
flowchart TD
    subgraph "CI Pipeline Stages"
        BuildStage["build stage"]
        TestStage["test stage"]
        CollectStage["collect_artifacts stage"]
    end
    
    subgraph "Linux Build Jobs"
        BuildLinuxPy27["build_wheel_linux_python27"]
        BuildLinuxPy35["build_wheel_linux_python35"]
        BuildLinuxPy36["build_wheel_linux_python36"]
        BuildLinuxPy37["build_wheel_linux_python37"]
        BuildLinuxPy38["build_wheel_linux_python38"]
        BuildLinuxPy39["build_wheel_linux_python39"]
    end
    
    subgraph "macOS Build Jobs"
        BuildMacPy27["build_wheel_mac_10_15_python27"]
        BuildMacPy35["build_wheel_mac_10_15_python35"]
        BuildMacPy36["build_wheel_mac_10_15_python36"]
        BuildMacPy37["build_wheel_mac_10_15_python37"]
        BuildMacPy38["build_wheel_mac_10_15_python38"]
        BuildMacPy39["build_wheel_mac_10_15_python39"]
    end
    
    BuildStage --> BuildLinuxPy27
    BuildStage --> BuildLinuxPy35
    BuildStage --> BuildLinuxPy36
    BuildStage --> BuildLinuxPy37
    BuildStage --> BuildLinuxPy38
    BuildStage --> BuildLinuxPy39
    
    BuildStage --> BuildMacPy27
    BuildStage --> BuildMacPy35
    BuildStage --> BuildMacPy36
    BuildStage --> BuildMacPy37
    BuildStage --> BuildMacPy38
    BuildStage --> BuildMacPy39
    
    BuildLinuxPy27 --> TestStage
    BuildMacPy27 --> TestStage
    TestStage --> CollectStage
```

Sources: [.gitlab-ci.yml:1-840]()

### CI Pipeline Structure

The pipeline consists of three stages:

1. **Build Stage**: Builds wheels for different platforms/Python versions
   - `build_wheel_linux_python*` jobs for Linux builds
   - `build_wheel_mac_10_15_python*` jobs for macOS builds
   - `build_dylib_*` jobs for building dynamic libraries

2. **Test Stage**: Runs C++, Python, and scenario tests
   - `test_cpp_*` jobs for C++ unit tests
   - `test_python_*` jobs for Python unit tests
   - `scenario_tests_*` jobs for end-to-end testing
   - `build_documentation` job for building docs

3. **Collect Artifacts Stage**: Gathers all build outputs in the `target/` directory

Sources: [.gitlab-ci.yml:11-840]()

## Python Package Structure

The Python package is built by `setup.py`, which handles dependency management and package configuration:

```mermaid
flowchart TD
    SetupPy["setup.py"]
    VersionInfo["VERSION = '6.4.2'"]
    
    subgraph "Package Classes"
        BinaryDist["BinaryDistribution class"]
        InstallEng["InstallEngine class"]
    end
    
    subgraph "Package Configuration"
        Dependencies["install_requires[]"]
        PlatformChecks["Platform/Architecture checks"]
        PackageData["package_data{}"]
    end
    
    SetupPy --> VersionInfo
    SetupPy --> BinaryDist
    SetupPy --> InstallEng
    InstallEng --> Dependencies
    SetupPy --> PlatformChecks
    SetupPy --> PackageData
```

Sources: [src/python/setup.py:1-258](), [src/python/turicreate/version_info.py:1-18]()

### Key Python Package Features

1. **Version Management**: Version controlled in `setup.py` (line 16) and `version_info.py`
2. **Minimal Package Option**: `--minimal` flag reduces dependencies via `InstallEngine` class
3. **Platform Validation**: Checks for 64-bit systems and minimum OS versions
4. **Dependency Management**: Different dependencies based on platform and Python version
5. **Package Data**: Includes all necessary binary files, visualization resources, etc.

Sources: [src/python/setup.py:15-177](), [src/python/setup.py:205-257]()

## Dependencies Management

Turi Create manages dependencies at two levels:

1. **Build Dependencies**: Required for compiling the source code
2. **Runtime Dependencies**: Required for running the installed package

### Build Dependencies

- C++ compiler with C++11 support
- CMake (≥ 3.12.0)
- Python development environment
- Platform-specific libraries (X11, BLAS, etc.)

Sources: [BUILD.md:35-52]()

### Runtime Dependencies

Runtime dependencies are defined in `requirements.txt` and `requirements-minimal.txt`:

| Package | Purpose | Full Package | Minimal Package |
|---------|---------|--------------|----------------|
| numpy | Core numerical operations | Required | Required |
| pandas | Data manipulation | Required | Required |
| pillow | Image processing | Required | Required |
| coremltools | Core ML export | Required | Excluded |
| scipy | Scientific computing | Required | Excluded |
| tensorflow | Neural network backend | Required | Excluded |
| resampy | Audio resampling | Required | Excluded |

Sources: [scripts/requirements.txt:1-32](), [scripts/requirements-minimal.txt:1-32](), [src/python/setup.py:166-177]()

## Troubleshooting and Best Practices

### Common Build Issues

1. **Missing Dependencies**: Ensure all required build dependencies are installed
2. **Compilation Errors**: Check for platform-specific issues (especially on macOS)
3. **Python Environment Problems**: Use the right version of virtualenv
4. **Docker Issues**: Ensure Docker has sufficient resources (at least 8GB RAM)

### Build Best Practices

1. Start with a clean environment: `./configure --cleanup`
2. For faster incremental builds, use Ninja: `./configure --builder=ninja`
3. Build in parallel with appropriate process count: `make -j4`
4. Use Docker for Linux builds to ensure compatibility

Sources: [BUILD.md:95-122](), [scripts/make_wheel.sh:100-158]()

---

# Page: Python Package

# Python Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitlab-ci.yml](.gitlab-ci.yml)
- [pyproject.toml](pyproject.toml)
- [scenario-tests/additional_requirements.txt](scenario-tests/additional_requirements.txt)
- [scenario-tests/run_scenario_tests.sh](scenario-tests/run_scenario_tests.sh)
- [scripts/Dockerfile-CentOS-6](scripts/Dockerfile-CentOS-6)
- [scripts/Dockerfile-Ubuntu-14.04](scripts/Dockerfile-Ubuntu-14.04)
- [scripts/Dockerfile-Ubuntu-18.04](scripts/Dockerfile-Ubuntu-18.04)
- [scripts/create_docker_images.sh](scripts/create_docker_images.sh)
- [scripts/get_docker_image.sh](scripts/get_docker_image.sh)
- [scripts/install_python_toolchain.sh](scripts/install_python_toolchain.sh)
- [scripts/make_documentation.sh](scripts/make_documentation.sh)
- [scripts/make_wheel.sh](scripts/make_wheel.sh)
- [scripts/requirements-minimal.txt](scripts/requirements-minimal.txt)
- [scripts/requirements.txt](scripts/requirements.txt)
- [scripts/run_cpp_tests.py](scripts/run_cpp_tests.py)
- [scripts/test_wheel.sh](scripts/test_wheel.sh)
- [scripts/update_version_number.sh](scripts/update_version_number.sh)
- [src/deployment/CMakeLists.txt](src/deployment/CMakeLists.txt)
- [src/deployment/recommender_initialization.cpp](src/deployment/recommender_initialization.cpp)
- [src/model_server/CMakeLists.txt](src/model_server/CMakeLists.txt)
- [src/model_server/lib/version_number.hpp](src/model_server/lib/version_number.hpp)
- [src/python/CMakeLists.txt](src/python/CMakeLists.txt)
- [src/python/setup.cfg](src/python/setup.cfg)
- [src/python/setup.py](src/python/setup.py)
- [src/python/turicreate/CMakeLists.txt](src/python/turicreate/CMakeLists.txt)
- [src/python/turicreate/_deps/__init__.py](src/python/turicreate/_deps/__init__.py)
- [src/python/turicreate/_deps/minimal_package.py](src/python/turicreate/_deps/minimal_package.py)
- [src/python/turicreate/test/test_minimal_pkg.py](src/python/turicreate/test/test_minimal_pkg.py)
- [src/python/turicreate/toolkits/audio_analysis/audio_analysis.py](src/python/turicreate/toolkits/audio_analysis/audio_analysis.py)
- [src/python/turicreate/version_info.py](src/python/turicreate/version_info.py)
- [tox.ini](tox.ini)

</details>



This document provides technical details about the Python package structure, build system, and deployment process for Turi Create. It covers how the package is built, packaged, and distributed, including the configuration of dependencies, platform compatibility, and package variants. For details about installation and usage, see [Getting Started](#1.1).

## Package Overview

Turi Create is distributed as a Python package through PyPI, supporting Python versions 2.7, 3.5-3.9 across macOS, Linux, and Windows platforms. The package contains both Python modules and compiled C++ binaries packaged as extension modules.

```mermaid
flowchart LR
    subgraph "Python Package Structure"
        TC["turicreate"]
        TC --> Core["Core Functionality"]
        TC --> Toolkits["ML Toolkits"]
        TC --> Vis["Visualization"]
        TC --> Binaries["Compiled Binaries"]
        
        Core --> SFrame["SFrame/SArray"]
        Core --> Unity["Unity Backend"]
        
        Toolkits --> CV["Computer Vision"]
        Toolkits --> Audio["Audio Analysis"] 
        Toolkits --> TS["Time Series"]
        
        Binaries --> SO["Shared Libraries (.so/.dylib/.dll)"]
        Binaries --> PYD["Python Extensions (.pyd)"]
        Binaries --> Cython["Cython Modules"]
    end
```

Sources: [src/python/setup.py:205-257]()

## Package Variants

Turi Create is available in two variants:

1. **Full Package**: Contains all functionality including ML toolkits, visualization, and data structures
2. **Minimal Package**: Contains only SFrame functionality without ML toolkits, reducing dependencies

The minimal package is specifically designed for users who only need the efficient SFrame data structure without the full ML toolkit suite. This is implemented through a package detection mechanism that checks if a user is importing optional dependencies.

```mermaid
flowchart TD
    subgraph "Package Variants"
        Full["Full Package"]
        Minimal["Minimal Package (+minimal suffix)"]
    end
    
    subgraph "Dependencies"
        CoreDeps["Core Dependencies"]
        OptionalDeps["Optional Dependencies"]
    end
    
    Full --> CoreDeps
    Full --> OptionalDeps
    Minimal --> CoreDeps
    
    CoreDeps --> Numpy["numpy"]
    CoreDeps --> Pandas["pandas"]
    CoreDeps --> Requests["requests"]
    CoreDeps --> Six["six"]
    
    OptionalDeps --> TensorFlow["tensorflow"]
    OptionalDeps --> CoreMLTools["coremltools"]
    OptionalDeps --> SciPy["scipy"]
    OptionalDeps --> Resampy["resampy"]
```

Sources: [src/python/setup.py:16-24](), [src/python/setup.py:38-64](), [src/python/turicreate/_deps/minimal_package.py:1-100]()

## Build System

The build system is responsible for compiling C++ components and creating Python wheel packages for distribution.

### Build Process Overview

```mermaid
flowchart TD
    source["Source Code"]
    configure["./configure"]
    make_wheel["make_wheel.sh"]
    
    subgraph "Build Steps"
        build_cpp["Build C++ Components"]
        set_version["Set Version Information"]
        package_wheel["Package Python Wheel"]
        strip["Strip Binaries"]
    end
    
    source --> configure
    configure --> make_wheel
    make_wheel --> build_cpp
    build_cpp --> set_version
    set_version --> package_wheel
    package_wheel --> strip
    
    strip --> wheels["Python Wheels (.whl)"]
    
    wheels --> full["turicreate-X.Y.Z-...whl"]
    wheels --> minimal["turicreate-X.Y.Z+minimal-...whl"]
```

Sources: [scripts/make_wheel.sh:180-206](), [scripts/make_wheel.sh:272-396]()

### Version and Build Information

Version information is managed in multiple places and synchronized during the build process:

1. Python package version: [src/python/setup.py:16]()
2. Python version module: [src/python/turicreate/version_info.py:14-17]()
3. C++ version string: [src/model_server/lib/version_number.hpp:6]()

The build process sets the version number, build number, and Git SHA hash to track builds.

Sources: [scripts/make_wheel.sh:398-414](), [scripts/update_version_number.sh:1-55]()

## Cross-Platform Support

Turi Create builds wheels for multiple platforms and Python versions through a combination of native builds and Docker-based builds.

### Platform Matrix

| Platform | Python Versions | Build Method |
|----------|----------------|--------------|
| macOS    | 2.7, 3.5-3.9   | Native build |
| Linux    | 2.7, 3.5-3.9   | Docker (CentOS 6) |
| Windows  | 2.7, 3.5-3.9   | Native build |

Sources: [.gitlab-ci.yml:11-246](), [scripts/make_wheel.sh:73-78]()

### Docker-Based Builds

For Linux builds, Docker containers are used to ensure compatibility with a wide range of Linux distributions. The build system uses CentOS 6 as a base to produce `manylinux1`-compatible wheels.

```mermaid
flowchart TD
    subgraph "Docker Build Process"
        Scripts["Repository Scripts"]
        DockerImages["Docker Images"]
        Build["Build Process in Container"]
        Output["Wheel Output"]
    end
    
    Scripts --> create["create_docker_images.sh"]
    create --> DockerImages
    
    DockerImages --> centos["CentOS 6 Image"]
    DockerImages --> ubuntu14["Ubuntu 14.04 Image"]
    DockerImages --> ubuntu18["Ubuntu 18.04 Image"]
    
    centos --> Build
    Build --> Output
```

Sources: [scripts/create_docker_images.sh:1-69](), [scripts/get_docker_image.sh:1-50](), [scripts/Dockerfile-CentOS-6:1-231](), [scripts/Dockerfile-Ubuntu-14.04:1-27](), [scripts/Dockerfile-Ubuntu-18.04:1-45]()

## Package Dependencies

Dependencies are managed through `requirements.txt` files and `setup.py`. Different dependencies are installed based on Python version and platform.

### Core Dependencies

These are always included, regardless of package variant:

```
numpy, pandas, pillow, prettytable, requests, six, decorator
```

### Additional Dependencies (Full Package Only)

```
coremltools, scipy, resampy, tensorflow
```

The requirements vary by Python version, with specific version constraints for compatibility.

Sources: [src/python/setup.py:166-197](), [scripts/requirements.txt:1-31](), [scripts/requirements-minimal.txt:1-31]()

## Continuous Integration

CI/CD pipelines automate the build and test process across all supported platforms and Python versions.

```mermaid
flowchart TD
    subgraph "CI Pipeline Stages"
        Build["Build Stage"]
        Test["Test Stage"]
        Collect["Collect Artifacts"]
    end
    
    Build --> py27["Python 2.7 Wheels"]
    Build --> py35["Python 3.5 Wheels"]
    Build --> py36["Python 3.6 Wheels"]
    Build --> py37["Python 3.7 Wheels"]
    Build --> py38["Python 3.8 Wheels"]
    Build --> py39["Python 3.9 Wheels"]
    
    py27 --> Test
    py35 --> Test
    py36 --> Test
    py37 --> Test
    py38 --> Test
    py39 --> Test
    
    Test --> unit["Unit Tests"]
    Test --> scenario["Scenario Tests"]
    Test --> docs["Documentation"]
    
    unit --> Collect
    scenario --> Collect
    docs --> Collect
```

Sources: [.gitlab-ci.yml:1-840]()

## Testing

The package includes several testing mechanisms:

1. **Unit Tests**: Test individual components
2. **Scenario Tests**: Test end-to-end workflows
3. **Smoke Tests**: Verify basic functionality after installation

Tests are run for both full and minimal package variants.

Sources: [scripts/test_wheel.sh:1-173](), [scenario-tests/run_scenario_tests.sh:1-123](), [src/python/turicreate/test/test_minimal_pkg.py:1-26]()

## Package Installation Structure

When installed, the package files are organized as follows:

```
site-packages/turicreate/
├── _cython/            # Compiled Cython extensions
├── toolkits/           # ML toolkit modules
├── visualization/      # Visualization components
├── *.so                # Shared libraries
├── *.dylib             # macOS dynamic libraries
├── *.dll               # Windows DLLs
├── Turi Create Visualization.app/  # macOS visualization app
└── Turi Create Visualization/       # Linux visualization app
```

The `setup.py` file defines what files are included in the package.

Sources: [src/python/setup.py:216-248](), [src/python/turicreate/CMakeLists.txt:1-83](), [src/python/CMakeLists.txt:1-33]()

## Development Environment Setup

For those working on Turi Create development, the installation process for the development environment is handled by:

1. `install_python_toolchain.sh`: Sets up Python virtual environment
2. The CMake build system: Compiles C++ code and builds extension modules

Sources: [scripts/install_python_toolchain.sh:1-82]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scenario-tests/additional_requirements.txt](scenario-tests/additional_requirements.txt)
- [scenario-tests/run_scenario_tests.sh](scenario-tests/run_scenario_tests.sh)
- [scripts/run_cpp_tests.py](scripts/run_cpp_tests.py)
- [scripts/update_version_number.sh](scripts/update_version_number.sh)
- [src/python/doc/source/turicreate.toolkits.image_analysis.rst](src/python/doc/source/turicreate.toolkits.image_analysis.rst)
- [src/python/turicreate/test/test_activity_classifier.py](src/python/turicreate/test/test_activity_classifier.py)
- [src/python/turicreate/test/test_image_classifier.py](src/python/turicreate/test/test_image_classifier.py)
- [src/python/turicreate/test/test_image_similarity.py](src/python/turicreate/test/test_image_similarity.py)
- [src/python/turicreate/test/test_one_shot_object_detector.py](src/python/turicreate/test/test_one_shot_object_detector.py)
- [src/python/turicreate/toolkits/_data_zoo.py](src/python/turicreate/toolkits/_data_zoo.py)
- [src/python/turicreate/toolkits/_internal_utils.py](src/python/turicreate/toolkits/_internal_utils.py)
- [src/python/turicreate/toolkits/_model.py](src/python/turicreate/toolkits/_model.py)
- [src/python/turicreate/toolkits/_tf_model.py](src/python/turicreate/toolkits/_tf_model.py)
- [src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py](src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py)
- [src/python/turicreate/toolkits/image_analysis/__init__.py](src/python/turicreate/toolkits/image_analysis/__init__.py)
- [src/python/turicreate/toolkits/image_analysis/image_analysis.py](src/python/turicreate/toolkits/image_analysis/image_analysis.py)
- [src/python/turicreate/toolkits/image_classifier/image_classifier.py](src/python/turicreate/toolkits/image_classifier/image_classifier.py)
- [src/python/turicreate/toolkits/image_similarity/image_similarity.py](src/python/turicreate/toolkits/image_similarity/image_similarity.py)
- [src/python/turicreate/toolkits/one_shot_object_detector/one_shot_object_detector.py](src/python/turicreate/toolkits/one_shot_object_detector/one_shot_object_detector.py)
- [src/python/turicreate/toolkits/one_shot_object_detector/util/_augmentation.py](src/python/turicreate/toolkits/one_shot_object_detector/util/_augmentation.py)
- [src/python/turicreate/toolkits/one_shot_object_detector/util/_error_handling.py](src/python/turicreate/toolkits/one_shot_object_detector/util/_error_handling.py)
- [userguide/sound_classifier/README.md](userguide/sound_classifier/README.md)
- [userguide/sound_classifier/advanced-usage.md](userguide/sound_classifier/advanced-usage.md)
- [userguide/sound_classifier/export-coreml.md](userguide/sound_classifier/export-coreml.md)
- [userguide/sound_classifier/how-it-works.md](userguide/sound_classifier/how-it-works.md)

</details>



This page documents the comprehensive testing framework used in the Turi Create codebase. It covers unit tests (both Python and C++), test utilities, and the scenario testing system. For information about how models are evaluated, see the respective model documentation pages in section 4 (Machine Learning Toolkits).

## 1. Testing Architecture Overview

Turi Create employs a multi-layered testing approach with different types of tests to ensure correctness at various levels of the codebase.

```mermaid
flowchart TD
    subgraph "Testing Framework"
        PythonUnitTests["Python Unit Tests"]
        CPPUnitTests["C++ Unit Tests"]
        ScenarioTests["Scenario Tests"]
        
        TestUtilities["Test Utilities"]
        
        PythonUnitTests --> TestUtilities
        CPPUnitTests --> CTest["CTest Infrastructure"]
        ScenarioTests --> VirtualEnv["Virtual Environment Setup"]
    end
    
    subgraph "Test Types"
        direction LR
        ModelTests["Model-specific Tests"]
        ToolkitTests["Toolkit Tests"]
        CoreTests["Core Infrastructure Tests"]
        
        PythonUnitTests --> ModelTests
        PythonUnitTests --> ToolkitTests
        CPPUnitTests --> CoreTests
    end
    
    subgraph "Test Environments"
        LocalTests["Local Environment"]
        DockerTests["Docker Environment"]
        
        ScenarioTests --> LocalTests
        ScenarioTests --> DockerTests
    end
```

Sources:
- [src/python/turicreate/test/test_activity_classifier.py:1-98]()
- [scripts/run_cpp_tests.py:1-50]()
- [scenario-tests/run_scenario_tests.sh:1-35]()

### 1.1 Directory Structure

The testing code is organized into several directories:

| Directory | Purpose |
|-----------|---------|
| `src/python/turicreate/test/` | Python unit tests for models and toolkits |
| `src/capi/` | C++ unit tests (`.cxxtest` files) |
| `scenario-tests/` | End-to-end scenario tests |
| `test/` | C++ unit test infrastructure |

Sources:
- [scripts/run_cpp_tests.py:119-143]()
- [scenario-tests/run_scenario_tests.sh:6-9]()

## 2. Python Unit Testing Framework

The Python unit tests are built on the standard `unittest` framework and follow a class-based approach with standardized patterns.

```mermaid
classDiagram
    class unittest.TestCase {
        +setUp()
        +tearDown()
        +setUpClass()
        +tearDownClass()
    }
    
    class ModelTestBase {
        +test_create()
        +test_predict()
        +test_evaluate()
        +test_save_and_load()
        +test_export_coreml()
    }
    
    class SpecificModelTest {
        +setUpClass()
        +test_specific_feature()
    }
    
    unittest.TestCase <|-- ModelTestBase
    ModelTestBase <|-- SpecificModelTest
```

Sources:
- [src/python/turicreate/test/test_activity_classifier.py:98-144]()
- [src/python/turicreate/test/test_image_classifier.py:86-145]()

### 2.1 Common Test Patterns

Most model test classes follow a standard pattern:

1. `setUpClass`: Create a model and test dataset
2. Tests for model creation with various parameters
3. Tests for model prediction functionality
4. Tests for model evaluation
5. Tests for save/load functionality
6. Tests for exporting to Core ML

Example test structure from ImageClassifierTest:

```
class ImageClassifierTest(unittest.TestCase):
    @classmethod
    def setUpClass(self):
        # Set up test data and create model
        
    def test_create_with_missing_value(self):
        # Test error handling
        
    def test_predict(self):
        # Test prediction functionality
        
    def test_export_coreml(self):
        # Test CoreML export
        
    def test_save_and_load(self):
        # Test serialization
```

Sources:
- [src/python/turicreate/test/test_image_classifier.py:86-144]()
- [src/python/turicreate/test/test_one_shot_object_detector.py:83-114]()

### 2.2 Test Utilities

The Turi Create codebase includes several test utilities to simplify test implementation:

```mermaid
flowchart LR
    subgraph "Test Utilities"
        TempDirectory["TempDirectory"]
        AssertLongerVerboseLogs["assert_longer_verbose_logs"]
        ToolkitTests["Toolkit-specific Test Utilities"]
    end
    
    subgraph "Usage in Tests"
        SaveLoad["Save/Load Tests"]
        VerbosityTests["Verbosity Tests"]
        SpecializedTests["Specialized Model Tests"]
    end
    
    TempDirectory --> SaveLoad
    AssertLongerVerboseLogs --> VerbosityTests
    ToolkitTests --> SpecializedTests
```

Sources:
- [src/python/turicreate/test/test_activity_classifier.py:201-203]()
- [src/python/turicreate/test/test_one_shot_object_detector.py:293-299]()

## 3. C++ Testing Framework

The C++ tests in Turi Create use a custom framework that integrates with CTest for test discovery and execution.

```mermaid
flowchart TD
    subgraph "C++ Testing Flow"
        CXXTest[".cxxtest Files"] --> CMake["CMake Test Configuration"]
        CMake --> CTest["CTest Runner"]
        CTest --> TestResults["Test Results"]
    end
    
    subgraph "Optimization Features"
        TestCache["Test Cache"]
        ParallelExecution["Parallel Execution"]
        RandomScheduling["Random Scheduling"]
    end
    
    CTest --> TestCache
    CTest --> ParallelExecution
    CTest --> RandomScheduling
```

Sources:
- [scripts/run_cpp_tests.py:119-204]()

### 3.1 Test Execution

C++ tests can be run using the `run_cpp_tests.py` script, which provides several features:

1. **Cache mechanism**: Tests that haven't changed can be skipped to speed up execution
2. **Parallel execution**: Tests can be executed in parallel using the `-j` flag
3. **Test filtering**: Tests can be included or excluded based on patterns
4. **Docker execution**: Tests can be run inside Docker containers

Sources:
- [scripts/run_cpp_tests.py:43-82]()
- [scripts/run_cpp_tests.py:143-204]()

### 3.2 Expensive Tests

The C++ testing framework identifies certain tests as "expensive" (time-consuming) and provides options to skip them or run only them:

```python
expensive_tests = [
    "boosted_trees_classifier_tests.cxxtest",
    "worker_pool_test.cxxtest",
    "sframe_test.cxxtest",
    # ...and others
]
```

Sources:
- [scripts/run_cpp_tests.py:119-131]()

## 4. Scenario Testing

Scenario tests provide end-to-end testing of the Turi Create package in realistic usage scenarios.

```mermaid
flowchart TD
    subgraph "Scenario Test Flow"
        TestWheel["Test Wheel/Egg"]
        VirtualEnv["Virtual Environment"]
        InstallPackage["Install Package"]
        RunScenarios["Run Scenario Tests"]
        TestResults["Test Results"]
    end
    
    TestWheel --> VirtualEnv
    VirtualEnv --> InstallPackage
    InstallPackage --> RunScenarios
    RunScenarios --> TestResults
    
    subgraph "Environment Options"
        Docker["Docker Container"]
        LocalEnv["Local Environment"]
    end
    
    Docker --> VirtualEnv
    LocalEnv --> VirtualEnv
```

Sources:
- [scenario-tests/run_scenario_tests.sh:80-116]()

### 4.1 Docker Environment Support

Scenario tests can be run in Docker containers with different Python versions:

- Python 2.7 on Ubuntu 14.04
- Python 3.5 on Ubuntu 14.04
- Python 3.6 on Ubuntu 18.04
- Python 3.7 on Ubuntu 18.04

This ensures compatibility across different execution environments.

Sources:
- [scenario-tests/run_scenario_tests.sh:56-60]()
- [scenario-tests/run_scenario_tests.sh:80-104]()

## 5. Testing Models in Turi Create

The Turi Create codebase includes comprehensive tests for each model type. These tests follow a standard pattern adapted to the specific model characteristics.

```mermaid
flowchart TD
    subgraph "Model Test Structure"
        SetUp["Set Up Test Data"]
        CreateModel["Create Model"]
        TestMethods["Test Methods"]
        ErrorHandling["Error Handling Tests"]
        ModelIO["Serialization Tests"]
        CoreMLExport["CoreML Export Tests"]
    end
    
    SetUp --> CreateModel
    CreateModel --> TestMethods
    TestMethods --> ErrorHandling
    TestMethods --> ModelIO
    TestMethods --> CoreMLExport
    
    subgraph "Common Test Methods"
        Predict["test_predict()"]
        Classify["test_classify()"]
        PredictTopK["test_predict_topk()"]
        Evaluate["test_evaluate()"]
        SaveLoad["test_save_and_load()"]
    end
    
    TestMethods --> Predict
    TestMethods --> Classify
    TestMethods --> PredictTopK
    TestMethods --> Evaluate
    TestMethods --> SaveLoad
```

Sources:
- [src/python/turicreate/test/test_activity_classifier.py:397-457]()
- [src/python/turicreate/test/test_image_classifier.py:182-288]()
- [src/python/turicreate/test/test_one_shot_object_detector.py:172-198]()

### 5.1 Model-Specific Test Examples

Different models have test cases adapted to their specific functionality:

| Model Type | Key Test Cases |
|------------|---------------|
| Image Classifier | Input validation, prediction, classify, predict_topk, CoreML export |
| Activity Classifier | Window-based prediction, auto validation set, CoreML export |
| One Shot Object Detector | Synthetic data generation, object detection, CoreML export |
| Image Similarity | Query functionality, similarity graph, CoreML export |

Sources:
- [src/python/turicreate/test/test_activity_classifier.py:260-311]()
- [src/python/turicreate/test/test_image_classifier.py:132-208]()
- [src/python/turicreate/test/test_one_shot_object_detector.py:122-134]()
- [src/python/turicreate/test/test_image_similarity.py:144-169]()

## 6. Running Tests

### 6.1 Running Python Tests

Python tests can be run using the standard Python unittest framework:

```bash
# Run all tests
python -m unittest discover -s turicreate/test

# Run a specific test
python -m unittest turicreate.test.test_image_classifier
```

### 6.2 Running C++ Tests

C++ tests can be run using the `run_cpp_tests.py` script:

```bash
# Run all tests
python scripts/run_cpp_tests.py

# Skip expensive tests
python scripts/run_cpp_tests.py --skip-expensive

# Run only expensive tests
python scripts/run_cpp_tests.py --only-expensive

# Run in Docker
python scripts/run_cpp_tests.py --docker
```

Sources:
- [scripts/run_cpp_tests.py:43-82]()
- [scripts/run_cpp_tests.py:111-118]()

### 6.3 Running Scenario Tests

Scenario tests can be run using the `run_scenario_tests.sh` script:

```bash
# Run against a specific wheel
./scenario-tests/run_scenario_tests.sh path_to_wheel.whl

# Run in Docker with Python 3.6
./scenario-tests/run_scenario_tests.sh path_to_wheel.whl --docker-python3.6

# Filter tests with include/exclude patterns
./scenario-tests/run_scenario_tests.sh path_to_wheel.whl --include=image --exclude=object_detector
```

Sources:
- [scenario-tests/run_scenario_tests.sh:14-65]()

## 7. Best Practices for Writing Tests

Based on the existing test code in Turi Create, here are some best practices for writing tests:

1. **Organize tests by model/toolkit**: Each model or toolkit should have its own test file
2. **Use standard unittest patterns**: Extend unittest.TestCase and follow conventions
3. **Test both normal operation and error cases**: Ensure proper error handling
4. **Test model serialization**: Always include tests for save/load functionality
5. **Test Core ML export when applicable**: For models that support Core ML export
6. **Use test utilities**: Leverage existing test utilities for common operations
7. **Make tests deterministic**: Use fixed random seeds when necessary

Sources:
- [src/python/turicreate/test/test_activity_classifier.py:234-257]()
- [src/python/turicreate/test/test_image_classifier.py:709-744]()

---

# Page: Machine Learning Toolkits

# Machine Learning Toolkits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LinuxGPU.md](LinuxGPU.md)
- [README.md](README.md)
- [src/python/doc/source/turicreate.toolkits.image_analysis.rst](src/python/doc/source/turicreate.toolkits.image_analysis.rst)
- [src/python/turicreate/test/test_activity_classifier.py](src/python/turicreate/test/test_activity_classifier.py)
- [src/python/turicreate/test/test_image_classifier.py](src/python/turicreate/test/test_image_classifier.py)
- [src/python/turicreate/test/test_image_similarity.py](src/python/turicreate/test/test_image_similarity.py)
- [src/python/turicreate/test/test_one_shot_object_detector.py](src/python/turicreate/test/test_one_shot_object_detector.py)
- [src/python/turicreate/toolkits/_data_zoo.py](src/python/turicreate/toolkits/_data_zoo.py)
- [src/python/turicreate/toolkits/_internal_utils.py](src/python/turicreate/toolkits/_internal_utils.py)
- [src/python/turicreate/toolkits/_model.py](src/python/turicreate/toolkits/_model.py)
- [src/python/turicreate/toolkits/_tf_model.py](src/python/turicreate/toolkits/_tf_model.py)
- [src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py](src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py)
- [src/python/turicreate/toolkits/image_analysis/__init__.py](src/python/turicreate/toolkits/image_analysis/__init__.py)
- [src/python/turicreate/toolkits/image_analysis/image_analysis.py](src/python/turicreate/toolkits/image_analysis/image_analysis.py)
- [src/python/turicreate/toolkits/image_classifier/image_classifier.py](src/python/turicreate/toolkits/image_classifier/image_classifier.py)
- [src/python/turicreate/toolkits/image_similarity/image_similarity.py](src/python/turicreate/toolkits/image_similarity/image_similarity.py)
- [src/python/turicreate/toolkits/one_shot_object_detector/one_shot_object_detector.py](src/python/turicreate/toolkits/one_shot_object_detector/one_shot_object_detector.py)
- [src/python/turicreate/toolkits/one_shot_object_detector/util/_augmentation.py](src/python/turicreate/toolkits/one_shot_object_detector/util/_augmentation.py)
- [src/python/turicreate/toolkits/one_shot_object_detector/util/_error_handling.py](src/python/turicreate/toolkits/one_shot_object_detector/util/_error_handling.py)
- [userguide/README.md](userguide/README.md)
- [userguide/SUMMARY.md](userguide/SUMMARY.md)
- [userguide/image_classifier/advanced-usage.md](userguide/image_classifier/advanced-usage.md)
- [userguide/image_classifier/export-coreml.md](userguide/image_classifier/export-coreml.md)
- [userguide/image_similarity/export-coreml.md](userguide/image_similarity/export-coreml.md)
- [userguide/style_transfer/README.md](userguide/style_transfer/README.md)
- [userguide/style_transfer/how-it-works.md](userguide/style_transfer/how-it-works.md)
- [userguide/style_transfer/images/stylized_sframe.png](userguide/style_transfer/images/stylized_sframe.png)

</details>



This page provides an overview of the machine learning toolkits available in Turi Create. The toolkits provide high-level interfaces for solving specific machine learning tasks, abstracting away much of the complexity involved in model selection, feature engineering, and hyperparameter tuning.

For information about system architecture and design, see [System Architecture](#2). For details on the build system, see [Build System](#3).

## Toolkit Architecture

The machine learning toolkits in Turi Create follow a common architectural pattern. Each toolkit provides a `create()` function to create a model, and each model has methods for making predictions, evaluating performance, and exporting to Core ML.

```mermaid
classDiagram
    class Model {
        +_native_name()
        +save(location)
        +summary()
        +__repr__()
    }
    
    class CustomModel {
        +_get_version()
        +_get_native_state()
        +_native_name()
        +_load_version()
        +save(location)
        +summary()
    }
    
    class ImageClassifier {
        +predict()
        +classify()
        +predict_topk()
        +evaluate()
        +export_coreml()
    }
    
    class ActivityClassifier {
        +predict()
        +classify()
        +predict_topk()
        +evaluate()
        +export_coreml()
    }
    
    class ObjectDetector {
        +predict()
        +evaluate()
        +export_coreml()
    }
    
    class ImageSimilarity {
        +query()
        +similarity_graph()
        +export_coreml()
    }
    
    class StyleTransfer {
        +stylize()
        +export_coreml()
    }
    
    Model <|-- CustomModel
    CustomModel <|-- ImageClassifier
    CustomModel <|-- ActivityClassifier
    CustomModel <|-- ObjectDetector
    CustomModel <|-- ImageSimilarity
    CustomModel <|-- StyleTransfer
```

Sources: [src/python/turicreate/toolkits/_model.py:304-505](). [src/python/turicreate/toolkits/image_classifier/image_classifier.py:362-420](). [src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py:213-255](). [src/python/turicreate/toolkits/image_similarity/image_similarity.py:209-250]().

## Toolkit Categories

Turi Create provides toolkits for a variety of machine learning tasks. These can be grouped by the type of data they process and the tasks they solve.

### Computer Vision Toolkits

```mermaid
graph TD
    subgraph "Computer Vision Toolkits"
        ImgClass["Image Classifier<br>(image_classifier)"]
        ImgSim["Image Similarity<br>(image_similarity)"]
        ObjDet["Object Detector<br>(object_detector)"]
        OneShotObjDet["One-Shot Object Detector<br>(one_shot_object_detector)"]
        StyleTrans["Style Transfer<br>(style_transfer)"]
        DrawClass["Drawing Classifier<br>(drawing_classifier)"]
    end
    
    ImgClass -->|"Uses"| FeatureExtraction["Feature Extraction<br>(ResNet, SqueezeNet, VisionFeaturePrint)"]
    ImgSim -->|"Uses"| FeatureExtraction
    ObjDet -->|"Uses"| YOLO["YOLO Model<br>(darknet-yolo)"]
    OneShotObjDet -->|"Augments data"| SyntheticGen["Synthetic Data Generation"]
    OneShotObjDet -->|"Uses"| ObjDet
    StyleTrans -->|"Uses"| NeuralStyleTransfer["Neural Style Transfer"]
    DrawClass -->|"Uses"| FeatureExtraction
```

Sources: [src/python/turicreate/toolkits/image_classifier/image_classifier.py:36-226](). [src/python/turicreate/toolkits/image_similarity/image_similarity.py:25-151](). [src/python/turicreate/toolkits/one_shot_object_detector/one_shot_object_detector.py:23-95](). [userguide/style_transfer/README.md:1-159]().

### Audio and Sensor Toolkits

```mermaid
graph TD
    subgraph "Audio and Sensor Toolkits"
        SoundClass["Sound Classifier<br>(sound_classifier)"]
        ActivityClass["Activity Classifier<br>(activity_classifier)"]
    end
    
    SoundClass -->|"Uses"| AudioFeatures["Audio Feature Extraction"]
    ActivityClass -->|"Uses"| LSTM["LSTM Neural Network"]
    ActivityClass -->|"Processes"| SensorData["Sensor Time Series<br>(Accelerometer, Gyroscope)"]
```

Sources: [src/python/turicreate/test/test_activity_classifier.py:23-145](). [src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py:27-201]().

### Text and Structured Data Toolkits

```mermaid
graph TD
    subgraph "Text and Structured Data Toolkits"
        TextClass["Text Classifier<br>(text_classifier)"]
        Recommender["Recommender<br>(recommender)"]
        ClassifierKit["General Classifiers<br>(logistic_classifier, etc.)"]
        RegressionKit["Regression Models<br>(linear_regression, etc.)"]
        ClusterKit["Clustering<br>(kmeans, dbscan)"]
    end
    
    TextClass -->|"Uses"| NLP["Text Feature Extraction"]
    ClassifierKit -->|"Supports"| MultipleMethods["Multiple Methods<br>(SVM, Random Forest, etc.)"]
    RegressionKit -->|"Supports"| RegressionMethods["Multiple Methods<br>(Linear, Boosted Trees, etc.)"]
```

Sources: [userguide/SUMMARY.md:1-77](). [userguide/README.md:60-69]().

## Common Toolkit Interface

Most toolkits follow a common pattern for model creation, prediction, and evaluation:

```mermaid
sequenceDiagram
    participant User
    participant Toolkit as "Toolkit Module"
    participant Model as "Model Object"
    participant CoreML as "Core ML Export"
    
    User->>Toolkit: create(dataset, parameters)
    Note over Toolkit: Process input data
    Note over Toolkit: Extract features
    Note over Toolkit: Train model
    Toolkit-->>User: model
    
    User->>Model: predict(new_data)
    Model-->>User: predictions
    
    User->>Model: evaluate(test_data)
    Model-->>User: evaluation metrics
    
    User->>Model: export_coreml('model.mlmodel')
    Model->>CoreML: Export model to Core ML format
    CoreML-->>User: Core ML model file
```

Sources: [src/python/turicreate/toolkits/image_classifier/image_classifier.py:36-226](). [src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py:27-201](). [userguide/image_classifier/export-coreml.md:1-33]().

## Toolkit Listing and Features

Below is a comprehensive list of the ML toolkits in Turi Create, with their key features and capabilities:

| Toolkit | Primary Class | Task | Input Data Type | GPU Support | Core ML Export |
|---------|---------------|------|----------------|-------------|----------------|
| Image Classifier | `ImageClassifier` | Classify images into categories | Images | Yes | Yes |
| Object Detector | `ObjectDetector` | Detect and locate objects in images | Images with annotations | Yes | Yes |
| One-Shot Object Detector | `OneShotObjectDetector` | Detect objects with minimal training examples | Single example image | Yes | Yes |
| Image Similarity | `ImageSimilarityModel` | Find similar images | Images | Yes | Yes |
| Style Transfer | `StyleTransfer` | Apply artistic styles to images | Content and style images | Yes | Yes |
| Drawing Classifier | `DrawingClassifier` | Classify hand-drawn sketches | Stroke or bitmap drawings | Yes | Yes |
| Activity Classifier | `ActivityClassifier` | Classify activities from sensor data | Time series data | Yes | Yes |
| Sound Classifier | `SoundClassifier` | Classify audio clips | Audio data | Yes | Yes |
| Text Classifier | `TextClassifier` | Classify text | Text data | No | Yes |
| Recommender | Various recommender models | Recommend items to users | User-item interaction data | No | Yes |
| Classifiers | Various classifier models | General classification | Tabular data | No | Yes |
| Regression | Various regression models | Predict numeric values | Tabular data | No | Yes |
| Clustering | Various clustering models | Group similar items | Tabular data | No | No |

Sources: [README.md:22-38](). [userguide/README.md:60-69](). [LinuxGPU.md:1-27]().

## Toolkit Creation Pattern

Most toolkits follow a common pattern for model creation. Here's a typical example:

```python
# For image classification
model = tc.image_classifier.create(data, target='label')

# For activity classification
model = tc.activity_classifier.create(data, session_id='session_id', target='activity')

# For object detection
model = tc.object_detector.create(data, annotations='annotations', feature='image')

# For one-shot object detection
model = tc.one_shot_object_detector.create(image, 'target_label')
```

Sources: [src/python/turicreate/toolkits/image_classifier/image_classifier.py:36-226](). [src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py:27-201](). [src/python/turicreate/toolkits/one_shot_object_detector/one_shot_object_detector.py:23-95]().

## Feature Extraction and Transfer Learning

Many of the visual toolkits use pre-trained neural networks for feature extraction. This technique, known as transfer learning, allows for high-quality models with less training data.

```mermaid
flowchart TD
    subgraph "Feature Extraction Process"
        Input["Input Data<br>(Images)"]
        PretrainedModel["Pre-trained Model<br>(ResNet-50, SqueezeNet, VisionFeaturePrint)"]
        Features["Extracted Features"]
        CustomModel["Custom Model<br>(Classifier, Similarity, etc.)"]
        Output["Output<br>(Predictions)"]
    end
    
    Input -->|"Preprocess"| PretrainedModel
    PretrainedModel -->|"Extract Features"| Features
    Features -->|"Train"| CustomModel
    CustomModel -->|"Predict"| Output
```

Sources: [src/python/turicreate/toolkits/image_analysis/image_analysis.py:196-261](). [src/python/turicreate/toolkits/image_classifier/image_classifier.py:243-295]().

## GPU Acceleration

Turi Create supports GPU acceleration for many of its toolkits, which can significantly speed up model training.

```mermaid
graph TD
    subgraph "GPU Support Matrix"
        GPU["GPU Acceleration"]
        
        subgraph "macOS"
            MacOS["macOS 10.13+"]
            MacOS10_14["macOS 10.14+ discrete GPUs<br>macOS 10.15+ integrated GPUs"]
        end
        
        subgraph "Linux"
            Linux["Linux NVIDIA GPUs"]
        end
    end
    
    GPU --- MacOS
    GPU --- MacOS10_14
    GPU --- Linux
    
    MacOS -->|"Supports"| ImgClass["Image Classification"]
    MacOS -->|"Supports"| ImgSim["Image Similarity"]
    MacOS -->|"Supports"| SoundClass["Sound Classification"]
    
    MacOS10_14 -->|"Supports"| ActClass["Activity Classification"]
    MacOS10_14 -->|"Supports"| ObjDet["Object Detection"]
    MacOS10_14 -->|"Supports"| OneShotObjDet["One Shot Object Detection"]
    MacOS10_14 -->|"Supports"| StyleTrans["Style Transfer"]
    
    Linux -->|"Supports"| ActClass
    Linux -->|"Supports"| DrawClass["Drawing Classification"]
    Linux -->|"Supports"| ImgClass
    Linux -->|"Supports"| ImgSim
    Linux -->|"Supports"| ObjDet
    Linux -->|"Supports"| OneShotObjDet
    Linux -->|"Supports"| SoundClass
    Linux -->|"Supports"| StyleTrans
```

Sources: [README.md:125-141](). [LinuxGPU.md:1-27](). [userguide/image_classifier/advanced-usage.md:68-86]().

## Core ML Integration

A key feature of Turi Create is its ability to export models to Core ML format for use in iOS, macOS, watchOS, and tvOS applications.

```mermaid
flowchart LR
    subgraph "Core ML Export Process"
        TuriModel["Turi Create Model"]
        ExportMethod["export_coreml() Method"]
        CoreMLModel["Core ML Model (.mlmodel)"]
        XcodeIntegration["Xcode Integration"]
        iOSApp["iOS/macOS Application"]
    end
    
    TuriModel -->|"Call"| ExportMethod
    ExportMethod -->|"Generate"| CoreMLModel
    CoreMLModel -->|"Import into"| XcodeIntegration
    XcodeIntegration -->|"Use in"| iOSApp
```

Sources: [userguide/image_classifier/export-coreml.md:1-33](). [userguide/image_similarity/export-coreml.md:1-33](). [src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py:255-275]().

## Data Handling and Preprocessing

Turi Create toolkits handle various forms of data preprocessing automatically, including feature extraction from images, audio, and text.

```mermaid
flowchart TD
    subgraph "Data Handling"
        Input["Input Data<br>(Various Formats)"]
        
        subgraph "Data Structures"
            SFrame["SFrame<br>(Tabular Data)"]
            SArray["SArray<br>(Column Data)"]
            Image["Image<br>(Image Data)"]
        end
        
        FeatureExtraction["Feature Extraction<br>(get_deep_features)"]
        ModelReady["Model-Ready Features"]
    end
    
    Input -->|"Load into"| SFrame
    SFrame -->|"Extract column"| SArray
    SArray -->|"Process"| FeatureExtraction
    FeatureExtraction -->|"Generate"| ModelReady
    ModelReady -->|"Used by"| Models["ML Models"]
```

Sources: [src/python/turicreate/toolkits/image_analysis/image_analysis.py:196-261](). [src/python/turicreate/toolkits/_internal_utils.py:95-124]().

## Advanced Toolkit Usage

Many toolkits provide advanced options for finer control over model creation and prediction:

```mermaid
flowchart TD
    subgraph "Advanced Usage Examples"
        ImgClassAdv["Image Classifier Advanced Usage"]
        GPUConfig["GPU Configuration"]
        CustomFeatures["Custom Feature Extraction"]
        Annotation["Data Annotation Tools"]
    end
    
    ImgClassAdv -->|"Includes"| ModelOptions["Model Options<br>(model='resnet-50'/'squeezenet_v1.1')"]
    ImgClassAdv -->|"Includes"| GPUConfig
    GPUConfig -->|"Configure with"| GPUSettings["tc.config.set_num_gpus()"]
    ImgClassAdv -->|"Includes"| Annotation
    Annotation -->|"Use"| AnnotationTool["tc.image_classifier.annotate()"]
```

Sources: [userguide/image_classifier/advanced-usage.md:1-86](). [src/python/turicreate/toolkits/image_classifier/image_classifier.py:36-226]().

## Implementation Details

The ML toolkits are implemented using a combination of Python, C++, and TensorFlow. The high-level interfaces are in Python, while performance-critical components are implemented in C++ or TensorFlow.

```mermaid
flowchart TD
    subgraph "Implementation Stack"
        PythonAPI["Python API Layer"]
        CppBackend["C++ Backend"]
        TensorFlow["TensorFlow Models"]
        GPUAcceleration["GPU Acceleration Layer"]
    end
    
    PythonAPI -->|"Calls"| CppBackend
    PythonAPI -->|"Uses"| TensorFlow
    CppBackend -->|"Utilizes"| GPUAcceleration
    TensorFlow -->|"Utilizes"| GPUAcceleration
```

Sources: [src/python/turicreate/toolkits/_tf_model.py:14-96](). [src/python/turicreate/toolkits/image_classifier/image_classifier.py:36-226](). [src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py:27-201]().

## Model Saving and Loading

All models created with Turi Create toolkits can be saved and loaded using common methods:

```python
# Save a model
model.save('my_model')

# Load a model
loaded_model = tc.load_model('my_model')
```

Sources: [src/python/turicreate/toolkits/_model.py:506-526](). [src/python/turicreate/toolkits/_model.py:33-166]().

## Further Resources

For more detailed information on specific toolkits, refer to the following resources:

- [Computer Vision](#4.1) - More details on image classification, object detection, and other vision toolkits
- [Time Series Analysis](#4.2) - Information on activity classification and other time series toolkits
- [Audio Analysis](#4.3) - Documentation for sound classification toolkit
- [Core ML Export](#5.1) - Details on exporting models to Core ML format
- [API Documentation](https://apple.github.io/turicreate/docs/api/) - Complete API documentation for all toolkits

Sources: [userguide/SUMMARY.md:1-77](). [userguide/README.md:1-93]().

---

# Page: Computer Vision

# Computer Vision

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/python/doc/source/turicreate.toolkits.image_analysis.rst](src/python/doc/source/turicreate.toolkits.image_analysis.rst)
- [src/python/turicreate/test/test_activity_classifier.py](src/python/turicreate/test/test_activity_classifier.py)
- [src/python/turicreate/test/test_image_classifier.py](src/python/turicreate/test/test_image_classifier.py)
- [src/python/turicreate/test/test_image_similarity.py](src/python/turicreate/test/test_image_similarity.py)
- [src/python/turicreate/test/test_one_shot_object_detector.py](src/python/turicreate/test/test_one_shot_object_detector.py)
- [src/python/turicreate/toolkits/_data_zoo.py](src/python/turicreate/toolkits/_data_zoo.py)
- [src/python/turicreate/toolkits/_internal_utils.py](src/python/turicreate/toolkits/_internal_utils.py)
- [src/python/turicreate/toolkits/_model.py](src/python/turicreate/toolkits/_model.py)
- [src/python/turicreate/toolkits/_tf_model.py](src/python/turicreate/toolkits/_tf_model.py)
- [src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py](src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py)
- [src/python/turicreate/toolkits/image_analysis/__init__.py](src/python/turicreate/toolkits/image_analysis/__init__.py)
- [src/python/turicreate/toolkits/image_analysis/image_analysis.py](src/python/turicreate/toolkits/image_analysis/image_analysis.py)
- [src/python/turicreate/toolkits/image_classifier/image_classifier.py](src/python/turicreate/toolkits/image_classifier/image_classifier.py)
- [src/python/turicreate/toolkits/image_similarity/image_similarity.py](src/python/turicreate/toolkits/image_similarity/image_similarity.py)
- [src/python/turicreate/toolkits/one_shot_object_detector/one_shot_object_detector.py](src/python/turicreate/toolkits/one_shot_object_detector/one_shot_object_detector.py)
- [src/python/turicreate/toolkits/one_shot_object_detector/util/_augmentation.py](src/python/turicreate/toolkits/one_shot_object_detector/util/_augmentation.py)
- [src/python/turicreate/toolkits/one_shot_object_detector/util/_error_handling.py](src/python/turicreate/toolkits/one_shot_object_detector/util/_error_handling.py)
- [src/toolkits/image_deep_feature_extractor/CMakeLists.txt](src/toolkits/image_deep_feature_extractor/CMakeLists.txt)
- [src/toolkits/image_deep_feature_extractor/class_registrations.cpp](src/toolkits/image_deep_feature_extractor/class_registrations.cpp)
- [src/toolkits/image_deep_feature_extractor/class_registrations.hpp](src/toolkits/image_deep_feature_extractor/class_registrations.hpp)
- [src/toolkits/image_deep_feature_extractor/image_deep_feature_extractor_toolkit.cpp](src/toolkits/image_deep_feature_extractor/image_deep_feature_extractor_toolkit.cpp)
- [src/toolkits/image_deep_feature_extractor/image_deep_feature_extractor_toolkit.hpp](src/toolkits/image_deep_feature_extractor/image_deep_feature_extractor_toolkit.hpp)
- [src/toolkits/image_deep_feature_extractor/image_feature_extractor.hpp](src/toolkits/image_deep_feature_extractor/image_feature_extractor.hpp)
- [src/toolkits/image_deep_feature_extractor/mlmodel_image_feature_extractor.hpp](src/toolkits/image_deep_feature_extractor/mlmodel_image_feature_extractor.hpp)
- [src/toolkits/image_deep_feature_extractor/mlmodel_image_feature_extractor.mm](src/toolkits/image_deep_feature_extractor/mlmodel_image_feature_extractor.mm)

</details>



This page documents the computer vision capabilities in Turi Create, their implementation details, and how they fit into the overall architecture. For information about time series analysis, see [Time Series Analysis](#4.2) and for audio analysis, see [Audio Analysis](#4.3).

## Overview

Turi Create provides several computer vision models that enable developers to train custom machine learning solutions on their own image data without deep expertise in computer vision or neural networks. All models follow a consistent API pattern, share a common infrastructure, and support export to Core ML for deployment on Apple devices.

```mermaid
flowchart TD
    subgraph "Computer Vision Models"
        ImgClassifier["Image Classifier"]
        ObjDetector["Object Detector"]
        OneShotDet["One-Shot Object Detector"]
        ImgSimilarity["Image Similarity"]
        StyleTransfer["Style Transfer"]
        DrawClassifier["Drawing Classifier"]
    end
    
    subgraph "Core Infrastructure"
        FeatureExtraction["Feature Extraction"]
        NeuralNetModels["Neural Network Models"]
        ModelInterface["Model Interface"]
        CoreMLExport["CoreML Export"]
    end
    
    ImgClassifier --> FeatureExtraction
    ImgSimilarity --> FeatureExtraction
    ObjDetector --> NeuralNetModels
    StyleTransfer --> NeuralNetModels
    DrawClassifier --> NeuralNetModels
    OneShotDet --> ObjDetector
    
    FeatureExtraction --> ModelInterface
    NeuralNetModels --> ModelInterface
    ModelInterface --> CoreMLExport
```

Sources:
- [src/python/turicreate/toolkits/image_classifier/image_classifier.py:25-226]()
- [src/python/turicreate/toolkits/image_similarity/image_similarity.py:25-127]()
- [src/python/turicreate/toolkits/one_shot_object_detector/one_shot_object_detector.py:23-92]()
- [src/python/turicreate/toolkits/_model.py:31-196]()

## Computer Vision Models

### Image Classification

The Image Classifier categorizes images into predefined classes through transfer learning on pre-trained deep neural networks. 

Key features:
- Uses pre-trained models (ResNet-50, SqueezeNet, VisionFeaturePrint_Scene)
- Extracts deep features from images and trains a logistic classifier on those features
- Supports evaluation, prediction with confidence scores, and top-k predictions

```python
# Basic usage pattern
model = tc.image_classifier.create(data, target='label', feature='image')
predictions = model.predict(new_data)
model.export_coreml('MyClassifier.mlmodel')
```

Implementation details:
- `ImageClassifier` class inherits from `CustomModel`
- Training process first extracts features using a pre-trained model
- Then trains a logistic classifier on these extracted features

```mermaid
flowchart LR
    subgraph "Image Classification Pipeline"
        Raw["Raw Images"] --> Features["Deep Features"]
        Features --> LogReg["Logistic Classifier"]
        LogReg --> Predictions["Class Predictions"]
    end
    
    subgraph "Implementation Components"
        ImgClassCreate["image_classifier.create()"]
        FeatureExtractor["_image_feature_extractor"]
        LogisticClassifier["tc.logistic_classifier"]
        CoreMLExport["export_coreml()"]
    end
    
    Raw -.-> ImgClassCreate
    ImgClassCreate --> FeatureExtractor
    FeatureExtractor --> Features
    Features -.-> LogisticClassifier
    LogisticClassifier --> LogReg
    LogReg -.-> CoreMLExport
```

Sources:
- [src/python/turicreate/toolkits/image_classifier/image_classifier.py:36-361]()
- [src/python/turicreate/toolkits/image_classifier/image_classifier.py:363-447]()
- [src/python/turicreate/test/test_image_classifier.py:87-135]()

### Object Detection

The Object Detector identifies and localizes objects within images, returning bounding box coordinates along with class predictions. It's based on the YOLO (You Only Look Once) architecture.

Key features:
- Detects multiple objects in a single image
- Returns bounding box coordinates, class labels, and confidence scores
- Exports to Core ML with optional non-maximum suppression

```python
# Basic usage pattern
model = tc.object_detector.create(data, annotations='annotations', feature='image')
detections = model.predict(new_data)
model.export_coreml('MyDetector.mlmodel')
```

Implementation details:
- Requires annotated data with bounding box coordinates
- Uses a custom TensorFlow implementation of YOLOv2
- Performs non-maximum suppression to eliminate overlapping predictions

Sources:
- [src/python/turicreate/test/test_one_shot_object_detector.py:83-146]()

### One-Shot Object Detection

The One-Shot Object Detector enables object detection with minimal training data - even just a single image of the target object. It uses synthetic data generation to augment the original images.

Key features:
- Requires only one image of the target object
- Automatically generates synthetic training data
- Builds on the standard Object Detector infrastructure

Implementation details:
- Generates training data by placing object images on various backgrounds
- Leverages the standard object detector for model training and prediction
- `OneShotObjectDetector` class wraps around an `ObjectDetector` instance

```mermaid
flowchart TD
    subgraph "One-Shot Object Detection"
        StartImg["Starter Images"] --> SyntheticGen["Synthetic Data Generation"]
        Backgrounds["Background Images"] --> SyntheticGen
        SyntheticGen --> TrainData["Training Dataset"]
        TrainData --> ObjDetector["Object Detector"]
        ObjDetector --> FinalModel["One-Shot Model"]
    end
    
    subgraph "Implementation Classes"
        OneShotCreate["one_shot_object_detector.create()"]
        PreviewSynthetic["preview_synthetic_training_data()"]
        ObjDetectorCreate["object_detector.create()"]
        OneShotClass["OneShotObjectDetector"]
    end
    
    StartImg -.-> OneShotCreate
    Backgrounds -.-> PreviewSynthetic
    OneShotCreate --> PreviewSynthetic
    PreviewSynthetic --> SyntheticGen
    TrainData -.-> ObjDetectorCreate
    ObjDetectorCreate --> ObjDetector
    FinalModel -.-> OneShotClass
```

Sources:
- [src/python/turicreate/toolkits/one_shot_object_detector/one_shot_object_detector.py:23-92]()
- [src/python/turicreate/toolkits/one_shot_object_detector/util/_augmentation.py:18-76]()
- [src/python/turicreate/test/test_one_shot_object_detector.py:83-146]()

### Image Similarity

The Image Similarity model finds visually similar images by extracting and comparing feature vectors.

Key features:
- Creates embeddings of images for similarity comparison
- Supports nearest-neighbor queries to find similar images
- Exports to Core ML for on-device similarity search

```python
# Basic usage pattern
model = tc.image_similarity.create(data, feature='image')
similar_images = model.query(query_image, k=10)
model.export_coreml('MySimilarityModel.mlmodel')
```

Implementation details:
- Extracts deep features from images using pre-trained models
- Creates a nearest neighbors index for efficient similarity search
- Returns distances between query images and reference images

Sources:
- [src/python/turicreate/toolkits/image_similarity/image_similarity.py:25-206]()
- [src/python/turicreate/test/test_image_similarity.py:77-146]()

## Feature Extraction Infrastructure

At the heart of Turi Create's computer vision capabilities is its feature extraction system, which converts raw images into meaningful feature vectors.

### Image Feature Extractors

The image feature extraction system supports multiple pre-trained models:

| Model Name | Feature Size | Input Shape | Primary Use Cases |
|------------|--------------|-------------|-------------------|
| ResNet-50 | 2048 | (3, 224, 224) | Image classification, similarity |
| SqueezeNet v1.1 | 1000 | (3, 227, 227) | Smaller model size with good accuracy |
| VisionFeaturePrint_Scene | 2048 | (3, 299, 299) | iOS/macOS optimized feature extraction |

```mermaid
classDiagram
    class image_feature_extractor {
        <<interface>>
        +coreml_spec() CoreML::Specification::Model
        +extract_features(gl_sarray images, bool verbose, size_t batch_size) gl_sarray
    }
    
    class mlmodel_image_feature_extractor {
        -impl* m_impl
        +mlmodel_image_feature_extractor(model_name, download_path)
        +coreml_spec() CoreML::Specification::Model
        +extract_features(gl_sarray images, bool verbose, size_t batch_size) gl_sarray
    }
    
    class image_deep_feature_extractor_toolkit {
        -image_feature_extractor* m_feature_extractor
        +init_options(options)
        +extract_features(gl_sframe, column_name, verbose, batch_size) gl_sarray
        +sarray_extract_features(gl_sarray, verbose, batch_size) gl_sarray
    }
    
    image_feature_extractor <|-- mlmodel_image_feature_extractor
    image_deep_feature_extractor_toolkit o-- image_feature_extractor
```

Key components:
- `image_feature_extractor` interface defines the API for feature extraction
- `mlmodel_image_feature_extractor` implements extraction using Core ML models
- Feature extractors operate in batch mode for efficient processing
- Python wrapper `_image_feature_extractor` provides access from toolkit code

Sources:
- [src/toolkits/image_deep_feature_extractor/image_feature_extractor.hpp:18-34]()
- [src/toolkits/image_deep_feature_extractor/mlmodel_image_feature_extractor.hpp:19-37]()
- [src/toolkits/image_deep_feature_extractor/mlmodel_image_feature_extractor.mm:30-342]()
- [src/python/turicreate/toolkits/image_analysis/image_analysis.py:196-260]()

### Deep Feature API

Turi Create provides utilities to extract deep features from images:

```python
# Extract deep features directly
features = tc.image_analysis.get_deep_features(images, model_name="resnet-50")

# Use extracted features for training
model = tc.image_classifier.create(data, feature=features, target='label')
```

This functionality is used internally by models but can also be accessed directly for custom workflows.

Sources:
- [src/python/turicreate/toolkits/image_analysis/image_analysis.py:196-260]()
- [src/python/turicreate/toolkits/image_classifier/image_classifier.py:252-295]()

## Model Architecture

The computer vision models follow a common architecture defined by the `Model` and `CustomModel` base classes.

```mermaid
classDiagram
    class Model {
        <<abstract>>
        +_native_name() string
        +_name() string
        +_get(field) value
        +save(location)
        +summary(output) 
    }
    
    class CustomModel {
        <<abstract>>
        +_get_version() int
        +_get_native_state() dict
        +save(location)
        +_native_name() string
        +_load_version(state, version) CustomModel
    }
    
    class ImageClassifier {
        -__proxy__ PythonProxy
        +_PYTHON_IMAGE_CLASSIFIER_VERSION int
        +_native_name() string
        +_get_version() int
        +_get_native_state() dict
        +_load_version(state, version) ImageClassifier
        +predict(dataset, output_type) SArray
        +export_coreml(filename)
    }
    
    class OneShotObjectDetector {
        -__proxy__ PythonProxy
        +_PYTHON_ONE_SHOT_OBJECT_DETECTOR_VERSION int
        +_native_name() string
        +_get_version() int
        +_get_native_state() dict
        +_load_version(state, version) OneShotObjectDetector
        +predict(dataset, confidence_threshold) SArray
        +export_coreml(filename)
    }
    
    class ImageSimilarityModel {
        -__proxy__ PythonProxy
        +_PYTHON_IMAGE_SIMILARITY_VERSION int
        +_native_name() string
        +_get_version() int
        +_get_native_state() dict
        +_load_version(state, version) ImageSimilarityModel
        +query(dataset, k) SFrame
        +export_coreml(filename)
    }
    
    CustomModel --|> Model
    ImageClassifier --|> CustomModel
    OneShotObjectDetector --|> CustomModel
    ImageSimilarityModel --|> CustomModel
```

This architecture provides:
- Common serialization/deserialization via `save()` and `load_model()`
- Consistent model interface with `predict()` and other methods
- Core ML export capability for all models
- Standardized model summary and inspection tools

Sources:
- [src/python/turicreate/toolkits/_model.py:31-196]()
- [src/python/turicreate/toolkits/_model.py:304-320]()
- [src/python/turicreate/toolkits/_model.py:432-569]()
- [src/python/turicreate/toolkits/_model.py:571-790]()

## Core ML Export

All computer vision models in Turi Create support export to Core ML format for deployment on Apple devices. The export process:

1. Converts model parameters to Core ML format
2. Adds appropriate metadata
3. Creates a Core ML model file (.mlmodel)

Each model's `export_coreml()` method handles the specific conversion process required for that model type.

```mermaid
flowchart LR
    subgraph "Turi Create Model"
        TuriModel["Model"] --> Export["export_coreml()"]
        ModelParams["Model Parameters"]
        FeatureExtractor["Feature Extractor"]
        
        TuriModel --- ModelParams
        TuriModel --- FeatureExtractor
    end
    
    subgraph "Core ML Conversion"
        Export --> CoreMLSpec["Core ML Specification"]
        CoreMLSpec --> Compile["Compile Model"]
        Compile --> CoreMLModel["Core ML Model (.mlmodel)"]
        
        Metadata["Add Metadata"]
        Export --> Metadata
        Metadata --> CoreMLSpec
    end
    
    subgraph "Deployment"
        CoreMLModel --> XcodeIntegration["Xcode Integration"]
        XcodeIntegration --> iOSApp["iOS/macOS Application"]
    end
```

Core ML export includes:
- Model architecture conversion
- Parameter export
- Input/output specification
- Metadata (author, version, license, etc.)
- Non-maximum suppression for object detectors (iOS 12+)

Sources:
- [src/python/turicreate/toolkits/image_classifier/image_classifier.py:425-423]()
- [src/python/turicreate/toolkits/one_shot_object_detector/one_shot_object_detector.py:168-255]()
- [src/python/turicreate/test/test_image_classifier.py:225-270]()
- [src/python/turicreate/test/test_one_shot_object_detector.py:208-254]()

## Image Processing Utilities

Turi Create provides several utilities for image processing:

### Loading Images

```python
# Load images from a directory
images = tc.image_analysis.load_images('path/to/images', recursive=True)
```

### Resizing Images

```python
# Resize a single image
resized_img = tc.image_analysis.resize(img, width=224, height=224, channels=3)

# Resize a collection of images
resized_images = tc.image_analysis.resize(image_sarray, 224, 224, 3)
```

These utilities simplify common image preparation tasks required for model training.

Sources:
- [src/python/turicreate/toolkits/image_analysis/image_analysis.py:26-85]()
- [src/python/turicreate/toolkits/image_analysis/image_analysis.py:100-193]()

## Common Patterns and Best Practices

All computer vision models in Turi Create follow a common pattern:

1. Prepare data in an SFrame with image and label/annotation columns
2. Create the model with appropriate parameters
3. Evaluate the model's performance
4. Make predictions on new data
5. Export to Core ML for deployment

This consistent API design makes it easy to use different models with minimal changes to your code.

```python
# Common pattern across all CV models
model = tc.<model_name>.create(data, feature='image', target='label')
results = model.evaluate(test_data)
predictions = model.predict(new_data)
model.export_coreml('Model.mlmodel')
```

Sources:
- [src/python/turicreate/toolkits/image_classifier/image_classifier.py:36-136]()
- [src/python/turicreate/toolkits/one_shot_object_detector/one_shot_object_detector.py:23-57]()
- [src/python/turicreate/toolkits/image_similarity/image_similarity.py:25-76]()

---

# Page: Object Detection

# Object Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ml/neural_net/model_spec.cpp](src/ml/neural_net/model_spec.cpp)
- [src/ml/neural_net/model_spec.hpp](src/ml/neural_net/model_spec.hpp)
- [src/python/turicreate/test/test_object_detector.py](src/python/turicreate/test/test_object_detector.py)
- [src/python/turicreate/toolkits/object_detector/object_detector.py](src/python/turicreate/toolkits/object_detector/object_detector.py)
- [src/toolkits/coreml_export/neural_net_models_exporter.cpp](src/toolkits/coreml_export/neural_net_models_exporter.cpp)
- [src/toolkits/coreml_export/neural_net_models_exporter.hpp](src/toolkits/coreml_export/neural_net_models_exporter.hpp)
- [src/toolkits/object_detection/object_detector.cpp](src/toolkits/object_detection/object_detector.cpp)
- [src/toolkits/object_detection/object_detector.hpp](src/toolkits/object_detection/object_detector.hpp)
- [src/toolkits/object_detection/od_darknet_yolo_model_trainer.cpp](src/toolkits/object_detection/od_darknet_yolo_model_trainer.cpp)
- [src/toolkits/object_detection/od_darknet_yolo_model_trainer.hpp](src/toolkits/object_detection/od_darknet_yolo_model_trainer.hpp)
- [src/toolkits/object_detection/od_data_iterator.cpp](src/toolkits/object_detection/od_data_iterator.cpp)
- [src/toolkits/object_detection/od_model_trainer.hpp](src/toolkits/object_detection/od_model_trainer.hpp)
- [src/toolkits/object_detection/od_serialization.cpp](src/toolkits/object_detection/od_serialization.cpp)
- [src/toolkits/object_detection/od_serialization.hpp](src/toolkits/object_detection/od_serialization.hpp)
- [test/unity/toolkits/coreml_export/test_neural_nets_model_exporter.cxx](test/unity/toolkits/coreml_export/test_neural_nets_model_exporter.cxx)
- [test/unity/toolkits/object_detection/CMakeLists.txt](test/unity/toolkits/object_detection/CMakeLists.txt)
- [test/unity/toolkits/object_detection/test_object_detector.cxx](test/unity/toolkits/object_detection/test_object_detector.cxx)

</details>



This document explains the object detection system in Turi Create, which allows users to train models that can locate and classify objects within images. The object detection implementation is based on the darknet-yolo architecture, providing a balance of speed and accuracy suitable for a variety of applications. For other related computer vision tasks, see pages on [Image Classification](#4.1.2) and [One-Shot Object Detection](#4.1.4).

## Overview

The object detection system enables users to:
- Train custom object detectors using labeled images
- Make predictions on new images to identify objects and their locations
- Evaluate model performance using standard metrics like mAP (mean Average Precision)
- Export models to Core ML format for deployment on Apple devices

The system is designed to be accessible to non-experts while maintaining the power and flexibility needed for advanced users.

```mermaid
flowchart TD
    subgraph "Object Detection System"
        OD["object_detector"]
        DO["DarknetYOLO Models"]
        DI["Data Iterator"]
        Eval["Evaluation Tools"]
        Export["CoreML Export"]
    end

    subgraph "Input"
        Images["Image Data"]
        Annotations["Bounding Box Annotations"]
    end

    subgraph "Output"
        Predictions["Bounding Box Predictions"]
        CoreML["CoreML Model"]
        Metrics["Performance Metrics"]
    end

    Images --> DI
    Annotations --> DI
    DI --> OD
    OD --> DO
    DO --> Predictions
    DO --> Eval
    Eval --> Metrics
    OD --> Export
    Export --> CoreML
```

Sources: 
- [src/toolkits/object_detection/object_detector.hpp:29-277](src/toolkits/object_detection/object_detector.hpp:29-277)
- [src/python/turicreate/toolkits/object_detector/object_detector.py:78-103](src/python/turicreate/toolkits/object_detector/object_detector.py:78-103)

## System Architecture

The object detection system follows a layered architecture with clear separation of concerns:

```mermaid
classDiagram
    direction TB
    
    class objectDetector {
        train()
        predict()
        evaluate()
        export_to_coreml()
    }
    
    class DarknetYOLOModelTrainer {
        AsTrainingBatchPublisher()
        AsInferenceBatchPublisher()
        DecodeOutputBatch()
        ExportToCoreML()
    }
    
    class DataIterator {
        next_batch()
        has_next_batch()
        class_labels()
    }
    
    class Checkpoint {
        config()
        weights()
        CreateModelTrainer()
        ExportToCoreML()
    }
    
    class EncodedBatch {
        iteration_id
        encoded_data
        annotations
        image_sizes
    }
    
    objectDetector --> DarknetYOLOModelTrainer : uses
    objectDetector --> DataIterator : uses
    objectDetector --> Checkpoint : maintains
    DarknetYOLOModelTrainer --> EncodedBatch : produces
```

Sources:
- [src/toolkits/object_detection/object_detector.hpp:29-277](src/toolkits/object_detection/object_detector.hpp:29-277)
- [src/toolkits/object_detection/od_model_trainer.hpp:166-181](src/toolkits/object_detection/od_model_trainer.hpp:166-181)
- [src/toolkits/object_detection/od_darknet_yolo_model_trainer.hpp:127-153](src/toolkits/object_detection/od_darknet_yolo_model_trainer.hpp:127-153)

### Core Components

1. **`object_detector` Class**: The main interface that users interact with, handling training, prediction, evaluation, and model export.

2. **`DarknetYOLOModelTrainer` Class**: Implements the training and inference logic specific to the darknet-yolo architecture.

3. **`data_iterator` Classes**: Handle loading and preprocessing of image data and annotations.

4. **`Checkpoint` Classes**: Store model parameters and configurations for serialization and restoration.

5. **`EncodedBatch`/`TrainingOutputBatch` Classes**: Data structures for passing information between system components.

Sources:
- [src/toolkits/object_detection/object_detector.cpp:105-265](src/toolkits/object_detection/object_detector.cpp:105-265)
- [src/toolkits/object_detection/od_model_trainer.hpp:26-184](src/toolkits/object_detection/od_model_trainer.hpp:26-184)

## Training Pipeline

The training pipeline transforms labeled images into a trained object detection model.

```mermaid
sequenceDiagram
    participant U as User
    participant OD as object_detector
    participant DI as data_iterator
    participant Aug as image_augmenter
    participant MT as ModelTrainer
    participant CM as compute_context

    U->>OD: train(data, annotations, options)
    OD->>OD: init_options(opts)
    OD->>DI: create_iterator(data)
    OD->>CM: create_compute_context()
    OD->>OD: infer_derived_options(context, iterator)
    CM->>Aug: create_augmenter(options)
    OD->>MT: create_trainer(config, mlmodel_path, random_seed)
    OD->>OD: connect_trainer(trainer, iterator, batch_size)
    
    loop Until max_iterations
        OD->>OD: iterate_training()
        DI->>MT: next_batch(batch_size)
        MT->>Aug: prepare_images(batch)
        MT->>MT: train_on_batch(images, annotations)
    end
    
    OD->>OD: finalize_training()
    OD->>OD: update_model_metrics(training_data, validation_data)
```

Sources:
- [src/toolkits/object_detection/object_detector.cpp:336-397](src/toolkits/object_detection/object_detector.cpp:336-397)
- [src/toolkits/object_detection/object_detector.cpp:872-961](src/toolkits/object_detection/object_detector.cpp:872-961)

### Key Training Steps

1. **Initialization**:
   - Process user options and set defaults for unspecified parameters
   - Create data iterator for training data
   - Initialize compute context for neural network operations
   - Set up model trainer with pre-trained weights and random initialization for final layers

2. **Training Loop**:
   - Fetch batches of training data
   - Apply image augmentation (random crops, flips, color adjustments)
   - Convert annotations to YOLO format targets
   - Forward pass through the network
   - Calculate loss and update weights
   - Periodically adjust learning rate according to schedule
   - Save model checkpoints

3. **Finalization**:
   - Complete any pending training batches
   - Compute final training and validation metrics
   - Update model state with summary statistics

Sources:
- [src/toolkits/object_detection/object_detector.cpp:872-961](src/toolkits/object_detection/object_detector.cpp:872-961)
- [src/toolkits/object_detection/od_darknet_yolo_model_trainer.cpp:297-366](src/toolkits/object_detection/od_darknet_yolo_model_trainer.cpp:297-366)

## Inference Pipeline

The inference pipeline applies a trained model to new images to detect objects.

```mermaid
flowchart TD
    subgraph "Inference"
        direction TB
        Raw["Raw Images"] --> DataIter["data_iterator"]
        DataIter --> Preprocess["Image Preprocessing"]
        Preprocess --> ModelInference["DarknetYOLO Inference"]
        ModelInference --> RawPredictions["Raw YOLO Predictions"]
        RawPredictions --> Decode["Decode Predictions"]
        Decode --> NMS["Non-Maximum Suppression"]
        NMS --> BBoxes["Bounding Box Predictions"]
    end
```

Sources:
- [src/toolkits/object_detection/object_detector.cpp:519-593](src/toolkits/object_detection/object_detector.cpp:519-593)
- [src/toolkits/object_detection/object_detector.cpp:625-684](src/toolkits/object_detection/object_detector.cpp:625-684)

### Prediction Process

1. **Data Preparation**:
   - Load images into a standardized format
   - Resize images to fit network input dimensions
   - Normalize pixel values

2. **Model Inference**:
   - Forward pass through the network
   - Generate raw YOLO format outputs

3. **Post-processing**:
   - Decode YOLO outputs into bounding box coordinates and class confidences
   - Apply confidence threshold to filter weak detections
   - Apply non-maximum suppression to eliminate redundant detections
   - Scale coordinates back to original image dimensions

4. **Result Formatting**:
   - Format results as dictionaries with label, confidence, and coordinates
   - Return as an SArray or list depending on input type

Sources:
- [src/toolkits/object_detection/object_detector.cpp:625-684](src/toolkits/object_detection/object_detector.cpp:625-684)
- [src/toolkits/object_detection/od_darknet_yolo_model_trainer.cpp:368-425](src/toolkits/object_detection/od_darknet_yolo_model_trainer.cpp:368-425)

## Model Evaluation

The system provides built-in evaluation capabilities using standard object detection metrics:

```mermaid
flowchart LR
    Model["Trained Model"] --> Predict["predict()"]
    GT["Ground Truth Annotations"] --> AP["Average Precision Calculator"]
    Predict --> AP
    AP --> mAP["mean Average Precision"]
    AP --> AP50["AP at IoU=0.50"]
    AP --> MAPS["mAP across IoU thresholds"]
```

Sources:
- [src/toolkits/object_detection/object_detector.cpp:400-454](src/toolkits/object_detection/object_detector.cpp:400-454)
- [src/toolkits/object_detection/object_detector.cpp:479-517](src/toolkits/object_detection/object_detector.cpp:479-517)

### Evaluation Metrics

- **Average Precision (AP)**: Area under the precision-recall curve for each class
- **AP50**: Average precision at IoU threshold of 0.5 (PASCAL VOC metric)
- **mAP**: Mean average precision across all classes
- **mAP across IoU thresholds**: Average AP calculated over multiple IoU thresholds (0.5, 0.55, ..., 0.95)

The evaluation process:
1. Makes predictions on the evaluation dataset
2. Compares predictions to ground truth annotations
3. Calculates precision and recall at different confidence thresholds
4. Computes area under the precision-recall curve for each class
5. Aggregates metrics across classes and IoU thresholds

Sources:
- [src/python/turicreate/toolkits/object_detector/object_detector.py:487-546](src/python/turicreate/toolkits/object_detector/object_detector.py:487-546)

## Core ML Export

The object detection model can be exported to Core ML format for deployment on Apple devices:

```mermaid
flowchart TD
    subgraph "Core ML Export Process"
        CP["Checkpoint"] --> Pipeline["Create Pipeline Spec"]
        Pipeline --> YOLO["Export Darknet YOLO"]
        YOLO --> NMS["Add Non-Maximum Suppression"]
        NMS --> Meta["Add Metadata"]
        Meta --> ML["Core ML Model"]
    end

    subgraph "Core ML Model Structure"
        Input["Image Input"] --> NeuralNetwork["YOLO Neural Network"]
        NeuralNetwork --> RawCoord["Raw Coordinates"]
        NeuralNetwork --> RawConf["Raw Confidence"]
        RawCoord --> NMSModel["Non-Maximum Suppression"]
        RawConf --> NMSModel
        IOU["IoU Threshold (Optional)"] --> NMSModel
        Conf["Confidence Threshold (Optional)"] --> NMSModel
        NMSModel --> Coordinates["Coordinates Output"]
        NMSModel --> Confidence["Confidence Output"]
    end
```

Sources:
- [src/toolkits/object_detection/object_detector.cpp:710-807](src/toolkits/object_detection/object_detector.cpp:710-807)
- [src/toolkits/coreml_export/neural_net_models_exporter.cpp:297-353](src/toolkits/coreml_export/neural_net_models_exporter.cpp:297-353)
- [src/toolkits/object_detection/od_serialization.cpp:152-177](src/toolkits/object_detection/od_serialization.cpp:152-177)

### Export Process

1. **Neural Network Export**:
   - Export the base Darknet-YOLO network as a Core ML neural network model
   - The network accepts an image input and produces raw coordinate and confidence outputs

2. **Non-Maximum Suppression**:
   - Add a Non-Maximum Suppression (NMS) model or layer to filter redundant detections
   - Configure with confidence threshold and IoU threshold parameters

3. **Pipeline Creation**:
   - Combine the neural network and NMS components into a pipeline
   - Define input and output interfaces

4. **Metadata Addition**:
   - Add model metadata including class labels, model type, and parameters
   - Include user-defined custom metadata

The exported Core ML model can be used in iOS and macOS applications, with APIs for both Swift and Objective-C.

Sources:
- [src/python/turicreate/toolkits/object_detector/object_detector.py:349-412](src/python/turicreate/toolkits/object_detector/object_detector.py:349-412)
- [src/toolkits/coreml_export/neural_net_models_exporter.cpp:297-353](src/toolkits/coreml_export/neural_net_models_exporter.cpp:297-353)

## Darknet-YOLO Implementation

The object detection system uses the Darknet-YOLO architecture, which is a single-stage detector known for its speed and reasonable accuracy.

```mermaid
flowchart TB
    subgraph "Darknet-YOLO Architecture"
        Input["Input Image (3×416×416)"] --> Conv0["Conv Layer 0"]
        Conv0 --> Pool0["Pool Layer 0"]
        Pool0 --> Conv1["Conv Layer 1"]
        Conv1 --> Pool1["Pool Layer 1"]
        Pool1 --> Conv2["Conv Layer 2"]
        Conv2 --> Pool2["Pool Layer 2"]
        Pool2 --> Conv3["Conv Layer 3"]
        Conv3 --> Pool3["Pool Layer 3"]
        Pool3 --> Conv4["Conv Layer 4"]
        Conv4 --> Pool4["Pool Layer 4"]
        Pool4 --> Conv5["Conv Layer 5"]
        Conv5 --> Pool5["Pool Layer 5"]
        Pool5 --> Conv6["Conv Layer 6"]
        Conv6 --> LeakyReLU6["Leaky ReLU 6"]
        LeakyReLU6 --> Conv7["Conv Layer 7"]
        Conv7 --> LeakyReLU7["Leaky ReLU 7"]
        LeakyReLU7 --> Conv8["Conv Layer 8 (Prediction)"]
        Conv8 --> YOLOOutput["YOLO Output (13×13×num_anchors×(5+num_classes))"]
    end
```

Sources:
- [src/toolkits/object_detection/od_serialization.cpp:68-150](src/toolkits/object_detection/od_serialization.cpp:68-150)
- [src/toolkits/object_detection/od_darknet_yolo_model_trainer.cpp:130-258](src/toolkits/object_detection/od_darknet_yolo_model_trainer.cpp:130-258)

### YOLO Architecture Details

1. **Base Network**:
   - Series of convolutional layers with batch normalization and leaky ReLU activations
   - Max pooling layers for spatial downsampling
   - Final feature map with spatial dimensions 13×13 (default)

2. **Prediction Layer**:
   - Final convolutional layer (Conv8) produces predictions
   - Output channels = num_anchor_boxes × (5 + num_classes)
   - 5 represents (x, y, width, height, objectness)
   - Each grid cell predicts multiple bounding boxes using anchor boxes

3. **Anchor Boxes**:
   - Pre-defined aspect ratios and scales (15 anchor boxes by default)
   - Help the network predict objects of different shapes and sizes

4. **Grid-Based Prediction**:
   - Image divided into grid cells (13×13 by default)
   - Each grid cell responsible for detecting objects centered within it
   - Multiple anchor boxes per grid cell allow detecting multiple objects

Sources:
- [src/toolkits/object_detection/od_darknet_yolo_model_trainer.cpp:40-61](src/toolkits/object_detection/od_darknet_yolo_model_trainer.cpp:40-61)
- [src/toolkits/object_detection/od_darknet_yolo_model_trainer.cpp:130-258](src/toolkits/object_detection/od_darknet_yolo_model_trainer.cpp:130-258)

## Data Handling

The object detection system includes specialized components for handling image data and annotations.

### Annotation Format

The system accepts annotations in the following format:

```
[
  {
    "label": "dog",
    "coordinates": {
      "x": 223,
      "y": 198,
      "width": 130,
      "height": 230
    }
  },
  {
    "label": "cat",
    "coordinates": {
      "x": 40,
      "y": 73,
      "width": 80,
      "height": 123
    }
  }
]
```

This format represents:
- A list of object instances in the image
- Each object has a class label and bounding box coordinates
- Coordinates specify the center (x, y) and dimensions (width, height) of the box

Sources:
- [src/python/turicreate/toolkits/object_detector/object_detector.py:107-114](src/python/turicreate/toolkits/object_detector/object_detector.py:107-114)
- [src/toolkits/object_detection/od_data_iterator.cpp:84-258](src/toolkits/object_detection/od_data_iterator.cpp:84-258)

### Data Iterator

The `data_iterator` class handles:
1. Loading images and annotations from SFrame
2. Validating and standardizing annotation format
3. Converting annotations to normalized coordinates
4. Supporting different coordinate systems (pixel or normalized)
5. Supporting different origin locations (top-left or bottom-left)
6. Supporting different annotation positions (center, top-left, or bottom-left)
7. Batching examples for training or inference

```mermaid
classDiagram
    class data_iterator {
        <<interface>>
        +has_next_batch() bool
        +next_batch(batch_size) vector~labeled_image~
        +class_labels() vector~string~
        +num_instances() size_t
    }
    
    class simple_data_iterator {
        -data: gl_sframe
        -repeat: bool
        -random_order: bool
        -current_row_index: size_t
        +simple_data_iterator(parameters)
    }
    
    class DataIterator {
        -impl: unique_ptr~data_iterator~
        -batch_size: size_t
        -last_iteration_id: int
        +Next() DataBatch
        +HasNext() bool
    }
    
    data_iterator <|-- simple_data_iterator
    data_iterator <-- DataIterator
```

Sources:
- [src/toolkits/object_detection/od_data_iterator.cpp:285-367](src/toolkits/object_detection/od_data_iterator.cpp:285-367)
- [src/toolkits/object_detection/od_model_trainer.hpp:188-213](src/toolkits/object_detection/od_model_trainer.hpp:188-213)

## Key Configuration Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `batch_size` | Number of images per training iteration | Auto-determined based on memory |
| `max_iterations` | Number of training iterations | Auto-determined based on dataset size |
| `grid_height` / `grid_width` | Dimensions of prediction grid | 13×13 |
| `model` | Object detection model architecture | "darknet-yolo" |
| `classes` | List of class labels | Inferred from data |
| `annotation_scale` | Scale of annotations: "pixel" or "normalized" | "pixel" |
| `annotation_origin` | Origin position: "top_left" or "bottom_left" | "top_left" |
| `annotation_position` | Position type: "center", "top_left", or "bottom_left" | "center" |
| `random_seed` | Seed for random weight initialization | Random value |
| `verbose` | Whether to print progress updates | true |

Sources:
- [src/toolkits/object_detection/object_detector.cpp:105-185](src/toolkits/object_detection/object_detector.cpp:105-185)
- [src/python/turicreate/toolkits/object_detector/object_detector.py:126-152](src/python/turicreate/toolkits/object_detector/object_detector.py:126-152)

## Usage

The Python API provides a simple interface to the object detection system:

1. **Creating a model**:
   ```python
   model = turicreate.object_detector.create(data, 
                                           annotations='annotations', 
                                           feature='image')
   ```

2. **Making predictions**:
   ```python
   predictions = model.predict(test_data)
   ```

3. **Evaluating performance**:
   ```python
   metrics = model.evaluate(test_data)
   print('mAP: {:.1%}'.format(metrics['mean_average_precision']))
   ```

4. **Exporting to Core ML**:
   ```python
   model.export_coreml('MyObjectDetector.mlmodel')
   ```

5. **Visualizing predictions**:
   ```python
   test_data['image_pred'] = turicreate.object_detector.util.draw_bounding_boxes(
       test_data['image'], predictions)
   ```

Sources:
- [src/python/turicreate/toolkits/object_detector/object_detector.py:164-175](src/python/turicreate/toolkits/object_detector/object_detector.py:164-175)
- [src/python/turicreate/toolkits/object_detector/object_detector.py:429-476](src/python/turicreate/toolkits/object_detector/object_detector.py:429-476)

---

# Page: Image Classification

# Image Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/python/doc/source/turicreate.toolkits.image_analysis.rst](src/python/doc/source/turicreate.toolkits.image_analysis.rst)
- [src/python/turicreate/test/test_activity_classifier.py](src/python/turicreate/test/test_activity_classifier.py)
- [src/python/turicreate/test/test_image_classifier.py](src/python/turicreate/test/test_image_classifier.py)
- [src/python/turicreate/test/test_image_similarity.py](src/python/turicreate/test/test_image_similarity.py)
- [src/python/turicreate/test/test_one_shot_object_detector.py](src/python/turicreate/test/test_one_shot_object_detector.py)
- [src/python/turicreate/toolkits/_data_zoo.py](src/python/turicreate/toolkits/_data_zoo.py)
- [src/python/turicreate/toolkits/_internal_utils.py](src/python/turicreate/toolkits/_internal_utils.py)
- [src/python/turicreate/toolkits/_model.py](src/python/turicreate/toolkits/_model.py)
- [src/python/turicreate/toolkits/_tf_model.py](src/python/turicreate/toolkits/_tf_model.py)
- [src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py](src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py)
- [src/python/turicreate/toolkits/image_analysis/__init__.py](src/python/turicreate/toolkits/image_analysis/__init__.py)
- [src/python/turicreate/toolkits/image_analysis/image_analysis.py](src/python/turicreate/toolkits/image_analysis/image_analysis.py)
- [src/python/turicreate/toolkits/image_classifier/image_classifier.py](src/python/turicreate/toolkits/image_classifier/image_classifier.py)
- [src/python/turicreate/toolkits/image_similarity/image_similarity.py](src/python/turicreate/toolkits/image_similarity/image_similarity.py)
- [src/python/turicreate/toolkits/one_shot_object_detector/one_shot_object_detector.py](src/python/turicreate/toolkits/one_shot_object_detector/one_shot_object_detector.py)
- [src/python/turicreate/toolkits/one_shot_object_detector/util/_augmentation.py](src/python/turicreate/toolkits/one_shot_object_detector/util/_augmentation.py)
- [src/python/turicreate/toolkits/one_shot_object_detector/util/_error_handling.py](src/python/turicreate/toolkits/one_shot_object_detector/util/_error_handling.py)
- [src/toolkits/image_deep_feature_extractor/CMakeLists.txt](src/toolkits/image_deep_feature_extractor/CMakeLists.txt)
- [src/toolkits/image_deep_feature_extractor/class_registrations.cpp](src/toolkits/image_deep_feature_extractor/class_registrations.cpp)
- [src/toolkits/image_deep_feature_extractor/class_registrations.hpp](src/toolkits/image_deep_feature_extractor/class_registrations.hpp)
- [src/toolkits/image_deep_feature_extractor/image_deep_feature_extractor_toolkit.cpp](src/toolkits/image_deep_feature_extractor/image_deep_feature_extractor_toolkit.cpp)
- [src/toolkits/image_deep_feature_extractor/image_deep_feature_extractor_toolkit.hpp](src/toolkits/image_deep_feature_extractor/image_deep_feature_extractor_toolkit.hpp)
- [src/toolkits/image_deep_feature_extractor/image_feature_extractor.hpp](src/toolkits/image_deep_feature_extractor/image_feature_extractor.hpp)
- [src/toolkits/image_deep_feature_extractor/mlmodel_image_feature_extractor.hpp](src/toolkits/image_deep_feature_extractor/mlmodel_image_feature_extractor.hpp)
- [src/toolkits/image_deep_feature_extractor/mlmodel_image_feature_extractor.mm](src/toolkits/image_deep_feature_extractor/mlmodel_image_feature_extractor.mm)

</details>



This document provides a technical overview of the Image Classification toolkit in Turi Create. This toolkit enables you to train models that can classify images based on their visual content. For related functionality, see [Image Similarity](#4.1.3) for finding similar images, [Object Detection](#4.1.1) for detecting and localizing objects within images, and [Drawing Classification](#4.1.4) for classifying hand-drawn sketches.

## Purpose and Capabilities

The Image Classification toolkit creates models that predict categorical labels for images. It uses transfer learning with pre-trained deep neural networks to achieve good performance without requiring large datasets or extensive training time. The resulting models can be:

- Used to make predictions on new images
- Evaluated for classification performance
- Exported to Core ML format for deployment on Apple devices

## Architecture and Components

The Image Classification architecture combines pre-trained feature extraction with a trainable classifier:

```mermaid
graph TD
    subgraph "Image Classification Architecture"
        Images[/"Input Images"/] --> FeatureExtractor["Feature Extractor"]
        Labels[/"Class Labels"/] --> Classifier["Logistic Classifier"]
        FeatureExtractor --> Features["Deep Features"]
        Features --> Classifier
        Classifier --> Model["Image Classifier Model"]
        Model --> Predict["Predictions"]
        Model --> Export["CoreML Export"]
    end
```

Sources: [src/python/turicreate/toolkits/image_classifier/image_classifier.py:34-344](), [src/python/turicreate/toolkits/image_analysis/image_analysis.py:196-260]()

### Key Components

1. **Feature Extractor**: Extracts meaningful features from images using a pre-trained deep neural network
2. **Logistic Classifier**: Trains on the extracted features to make predictions
3. **ImageClassifier Model**: Combines the feature extractor and classifier into a single model

The following diagram shows the detailed class structure:

```mermaid
classDiagram
    class ImageClassifier {
        -__proxy__: PythonProxy
        +classifier: LogisticClassifier
        +feature_extractor: FeatureExtractor
        +model: string
        +input_image_shape: tuple
        +predict()
        +classify()
        +evaluate()
        +predict_topk()
        +export_coreml()
    }
    
    class FeatureExtractor {
        +extract_features()
    }
    
    class LogisticClassifier {
        +predict()
        +predict_probability()
        +predict_topk()
    }
    
    ImageClassifier --> FeatureExtractor: uses
    ImageClassifier --> LogisticClassifier: uses
```

Sources: [src/python/turicreate/toolkits/image_classifier/image_classifier.py:363-448](), [src/python/turicreate/toolkits/_model.py:431-505]()

## Creating an Image Classifier

The main entry point is the `create()` function which processes input data, extracts features, and trains a classifier:

```mermaid
sequenceDiagram
    participant User
    participant create as tc.image_classifier.create()
    participant extractor as Feature Extractor
    participant classifier as LogisticClassifier
    
    User->>create: SFrame(images, labels)
    create->>extractor: Extract features from images
    extractor->>create: Return extracted features
    create->>classifier: Train on extracted features
    classifier->>create: Return trained classifier
    create->>User: Return ImageClassifier model
```

Sources: [src/python/turicreate/toolkits/image_classifier/image_classifier.py:36-361]()

### Feature Extraction Options

The toolkit supports several pre-trained deep learning models for feature extraction:

| Model | Description | Input Shape | Feature Size | File Size | Platform Requirements |
|-------|-------------|-------------|--------------|-----------|------------------------|
| resnet-50 | Deep residual network | (3, 224, 224) | 2048 | ~90MB | All platforms |
| squeezenet_v1.1 | Compact CNN architecture | (3, 227, 227) | 1000 | ~4.7MB | All platforms |
| VisionFeaturePrint_Scene | OS-native feature extractor | (3, 299, 299) | 2048 | ~41KB | macOS 10.14+, iOS 12.0+ |

Sources: [src/python/turicreate/toolkits/image_classifier/image_classifier.py:147-163](), [src/python/turicreate/toolkits/image_analysis/image_analysis.py:20-24]()

### Internal Implementation Flow

The following diagram shows the detailed flow during model creation:

```mermaid
graph TD
    subgraph "image_classifier.create() flow"
        Create["create()"] --> ValidateInput["Validate input parameters"]
        ValidateInput --> DetectFeature["Determine feature column type"]
        DetectFeature -->|Image type| ExtractFeatures["Extract features using feature_extractor"]
        DetectFeature -->|Already extracted| UseFeatures["Use provided features"]
        ExtractFeatures --> TrainClassifier["Train logistic classifier"]
        UseFeatures --> TrainClassifier
        TrainClassifier --> CreateModel["Create ImageClassifier instance"]
    end
    
    subgraph "Feature extraction implementation"
        ExtractFeatures --> SelectModel["Select pre-trained model"]
        SelectModel --> ProcessBatches["Process images in batches"]
        ProcessBatches --> ReturnFeatures["Return feature vectors"]
    end
```

Sources: [src/python/turicreate/toolkits/image_classifier/image_classifier.py:226-360](), [src/toolkits/image_deep_feature_extractor/mlmodel_image_feature_extractor.mm:384-386]()

## Using the Image Classifier

The ImageClassifier model provides several methods for inference and evaluation:

### Prediction Methods

| Method | Description | Output |
|--------|-------------|--------|
| `predict()` | Predict class labels or probability vectors | SArray |
| `predict_topk()` | Get top-k predictions with probabilities or ranks | SFrame |
| `classify()` | Get both predictions and probabilities | SFrame |
| `evaluate()` | Compute evaluation metrics (accuracy, precision, recall, etc.) | Dict |

Sources: [src/python/turicreate/toolkits/image_classifier/image_classifier.py:425-448](), [src/python/turicreate/test/test_image_classifier.py:182-205]()

### Prediction Process

```mermaid
graph LR
    subgraph "Prediction Pipeline"
        Input["Input Image"] --> Resize["Resize to model input shape"]
        Resize --> ExtractFeatures["Extract features"]
        ExtractFeatures --> Classify["Apply logistic classifier"]
        Classify --> Output["Output prediction"]
    end
```

Sources: [src/python/turicreate/test/test_image_classifier.py:246-270]()

## Core ML Export

The model can be exported to Core ML format for deployment on Apple devices:

```mermaid
graph TD
    subgraph "CoreML Export Process"
        ICModel["ImageClassifier Model"] --> Export["export_coreml()"]
        Export --> MLModel["CoreML Model"]
        MLModel --> iOS["iOS/macOS App"]
    end
    
    subgraph "Exported Model Components"
        MLModel --> FeatureExtractor["Neural Network Feature Extractor"]
        MLModel --> Classifier["Classifier Layer"]
        MLModel --> Metadata["Model Metadata"]
    end
```

Sources: [src/python/turicreate/test/test_image_classifier.py:225-244](), [src/python/turicreate/toolkits/image_classifier/image_classifier.py:376-392]()

The exported CoreML model includes:
- The feature extraction neural network
- A classifier layer
- Metadata including class names, feature column name, and Turi Create version

## Implementation Details

### Feature Extraction 

The feature extraction process uses pre-trained neural networks to convert images into numerical feature vectors:

```mermaid
graph TD
    subgraph "Feature Extraction Implementation"
        Image["Input Image"] --> Preprocess["Preprocess Image (resize, normalize)"]
        Preprocess --> ForwardPass["Run neural network forward pass"]
        ForwardPass --> ExtractLayer["Extract features from specific layer"]
        ExtractLayer --> FeatureVector["Feature vector"]
    end
```

On macOS, the feature extraction can leverage GPU acceleration through Metal Performance Shaders when available.

Sources: [src/toolkits/image_deep_feature_extractor/mlmodel_image_feature_extractor.mm:166-376](), [src/python/turicreate/toolkits/image_analysis/image_analysis.py:100-193]()

### ImageClassifier Class Structure

The `ImageClassifier` class is a custom model that inherits from `_CustomModel` and uses the Python proxy pattern to maintain state:

```mermaid
graph TD
    subgraph "ImageClassifier Class Hierarchy"
        CustomModel["_CustomModel"] --> ImageClassifier["ImageClassifier"]
        PythonProxy["PythonProxy"] --> State["Internal State Dictionary"]
        ImageClassifier --> PythonProxy
    end
    
    subgraph "State Contents"
        State --> Classifier["classifier: LogisticClassifier"]
        State --> FeatureExtractor["feature_extractor: FeatureExtractor"]
        State --> Model["model: string"]
        State --> InputShape["input_image_shape: tuple"]
        State --> Classes["classes: list"]
        State --> Other["Other metadata..."]
    end
```

Sources: [src/python/turicreate/toolkits/image_classifier/image_classifier.py:363-423](), [src/python/turicreate/toolkits/_model.py:322-357]()

## Usage Example

Here's a simplified workflow for using the Image Classification toolkit:

1. Create a dataset with images and labels
2. Train a model using `tc.image_classifier.create()`
3. Make predictions with `model.predict()` or `model.classify()`
4. Evaluate model performance with `model.evaluate()`
5. Export the model to Core ML using `model.export_coreml()`

Sources: [src/python/turicreate/toolkits/image_classifier/image_classifier.py:207-225](), [src/python/turicreate/test/test_image_classifier.py:326-343]()

## Performance Considerations

- The feature extraction step is computationally intensive but only performed once during training
- Batch size can be adjusted to manage memory usage vs. performance tradeoffs
- Model size varies significantly based on the chosen feature extractor
- VisionFeaturePrint_Scene offers the smallest exported model size but has platform restrictions
- For mobile deployment, SqueezeNet provides a good balance of accuracy and model size

Sources: [src/python/turicreate/toolkits/image_classifier/image_classifier.py:199-202](), [src/toolkits/image_deep_feature_extractor/mlmodel_image_feature_extractor.mm:166-194]()

---

# Page: Style Transfer

# Style Transfer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ml/neural_net/combine_iterator.hpp](src/ml/neural_net/combine_iterator.hpp)
- [src/python/turicreate/test/test_style_transfer.py](src/python/turicreate/test/test_style_transfer.py)
- [src/python/turicreate/toolkits/style_transfer/style_transfer.py](src/python/turicreate/toolkits/style_transfer/style_transfer.py)
- [src/toolkits/style_transfer/CMakeLists.txt](src/toolkits/style_transfer/CMakeLists.txt)
- [src/toolkits/style_transfer/st_model_trainer.cpp](src/toolkits/style_transfer/st_model_trainer.cpp)
- [src/toolkits/style_transfer/st_model_trainer.hpp](src/toolkits/style_transfer/st_model_trainer.hpp)
- [src/toolkits/style_transfer/st_resnet16_model_trainer.cpp](src/toolkits/style_transfer/st_resnet16_model_trainer.cpp)
- [src/toolkits/style_transfer/st_resnet16_model_trainer.hpp](src/toolkits/style_transfer/st_resnet16_model_trainer.hpp)
- [src/toolkits/style_transfer/style_transfer.cpp](src/toolkits/style_transfer/style_transfer.cpp)
- [src/toolkits/style_transfer/style_transfer.hpp](src/toolkits/style_transfer/style_transfer.hpp)
- [src/toolkits/style_transfer/style_transfer_data_iterator.cpp](src/toolkits/style_transfer/style_transfer_data_iterator.cpp)
- [src/toolkits/style_transfer/style_transfer_data_iterator.hpp](src/toolkits/style_transfer/style_transfer_data_iterator.hpp)

</details>



This document describes the Style Transfer module in Turi Create, which enables users to apply artistic styles to images using neural networks. The implementation uses a ResNet-16 based architecture that transforms content images according to reference style images. The system allows for training on multiple styles and applying them to arbitrary content images.

## System Overview

The Style Transfer module consists of several interconnected components that handle everything from data preparation to model training and inference.

```mermaid
graph TD
    subgraph "User Interface"
        PythonAPI["Python API"]
    end
    
    subgraph "Core Components"
        StyleTransfer["style_transfer class"]
        DataIterator["style_transfer_data_iterator"]
        ModelTrainer["ModelTrainer"]
        Checkpoint["Checkpoint"]
    end
    
    subgraph "Neural Network"
        ComputeContext["compute_context"]
        ModelBackend["model_backend"]
        ResNet16["ResNet-16 Architecture"]
        VGG16["VGG-16 (feature extraction)"]
    end
    
    PythonAPI --> StyleTransfer
    StyleTransfer --> DataIterator
    StyleTransfer --> ModelTrainer
    StyleTransfer --> Checkpoint
    ModelTrainer --> ComputeContext
    ComputeContext --> ModelBackend
    ModelBackend --> ResNet16
    ModelBackend --> VGG16
```

Sources: [src/toolkits/style_transfer/style_transfer.hpp:36-230](), [src/toolkits/style_transfer/style_transfer.cpp:8-39]()

## Data Flow and Processing

The style transfer system processes data through several stages, from raw images to stylized outputs.

```mermaid
flowchart LR
    subgraph "Input"
        ContentImages["Content Images"]
        StyleImages["Style Images"]
    end
    
    subgraph "Processing"
        Iterator["Data Iterator"]
        Batching["Batch Preparation"]
        Encoding["Feature Encoding"]
    end
    
    subgraph "Model"
        Training["Training"]
        Inference["Inference"]
        Checkpoint["Checkpointing"]
    end
    
    subgraph "Output"
        StylizedImages["Stylized Images"]
        CoreMLModel["CoreML Model"]
    end
    
    ContentImages --> Iterator
    StyleImages --> Iterator
    Iterator --> Batching
    Batching --> Encoding
    Encoding --> Training
    Encoding --> Inference
    Training --> Checkpoint
    Inference --> StylizedImages
    Checkpoint --> CoreMLModel
```

Sources: [src/toolkits/style_transfer/style_transfer_data_iterator.cpp:39-114](), [src/toolkits/style_transfer/style_transfer.cpp:150-254]()

## Key Components

### Style Transfer Class

The `style_transfer` class is the central component that manages the entire style transfer process. It handles model initialization, training, inference, and serialization.

```mermaid
classDiagram
    class style_transfer {
        +init_options(opts)
        +train(style, content, opts)
        +iterate_training()
        +stylize(images, style, opts)
        +get_styles(style_index)
        +export_to_coreml(filename, ...)
        -read_checkpoint()
        -create_compute_context()
        -create_iterator()
    }
    
    class ml_model_base {
        +save_impl()
        +load_version()
    }
    
    ml_model_base <|-- style_transfer
```

The class provides methods for:
- Training on style and content images
- Applying learned styles to new content images
- Managing model checkpoints
- Exporting to CoreML format

Sources: [src/toolkits/style_transfer/style_transfer.hpp:36-230](), [src/toolkits/style_transfer/style_transfer.cpp:283-866]()

### Data Iterator

The `style_transfer_data_iterator` handles loading, preprocessing, and batching of images for training and inference.

```mermaid
classDiagram
    class data_iterator {
        <<interface>>
        +has_next_batch()
        +next_batch(batch_size)
        +reset()
    }
    
    class style_transfer_data_iterator {
        -m_style_images
        -m_content_images
        -m_repeat
        -m_shuffle
        -m_mode
        +has_next_batch()
        +next_batch(batch_size)
        +reset()
    }
    
    class st_example {
        +content_image
        +style_image
        +style_index
    }
    
    data_iterator <|-- style_transfer_data_iterator
    style_transfer_data_iterator --> st_example
```

Key features include:
- Support for both training and inference modes
- Optional shuffling of data for better training
- Handling of repeated iterations over data

Sources: [src/toolkits/style_transfer/style_transfer_data_iterator.hpp:18-93](), [src/toolkits/style_transfer/style_transfer_data_iterator.cpp:17-114]()

### Model Trainer

The model trainer manages the neural network operations, delegating to the appropriate compute context and backend.

```mermaid
classDiagram
    class ModelTrainer {
        <<abstract>>
        +config()
        +SupportsLossComponents()
        +AsTrainingBatchPublisher()
        +AsInferenceBatchPublisher()
        +AsCheckpointPublisher()
        #CreateTrainingBackend()
        #CreateInferenceBackend()
    }
    
    class ResNet16ModelTrainer {
        +SupportsLossComponents()
        +AsCheckpointPublisher()
        #CreateTrainingBackend()
        #CreateInferenceBackend()
    }
    
    ModelTrainer <|-- ResNet16ModelTrainer
```

The trainer handles:
- Batch processing for training and inference
- Loss calculation and reporting
- Model checkpointing

Sources: [src/toolkits/style_transfer/st_model_trainer.hpp:198-245](), [src/toolkits/style_transfer/st_resnet16_model_trainer.hpp:34-69]()

### Checkpoint System

The checkpoint system manages model state for saving, loading, and exporting.

```mermaid
classDiagram
    class Checkpoint {
        <<abstract>>
        +config()
        +weights()
        +CreateModelTrainer()
        +ExportToCoreML()
    }
    
    class ResNet16Checkpoint {
        +CreateModelTrainer()
        +ExportToCoreML()
    }
    
    Checkpoint <|-- ResNet16Checkpoint
```

Checkpoints enable:
- Saving and loading models during and after training
- Exporting models to CoreML format
- Resuming training from a previous state

Sources: [src/toolkits/style_transfer/st_model_trainer.hpp:166-195](), [src/toolkits/style_transfer/st_resnet16_model_trainer.hpp:19-32]()

## Training Process

The training process combines content and style images to learn the style transformation.

```mermaid
sequenceDiagram
    participant User
    participant ST as style_transfer
    participant DI as data_iterator
    participant MT as ModelTrainer
    participant NN as Neural Network
    
    User->>ST: train(style, content, opts)
    ST->>ST: init_training()
    ST->>DI: create_iterator()
    ST->>ST: create_checkpoint()
    ST->>MT: connect_trainer()
    
    loop Until max_iterations
        ST->>MT: iterate_training()
        MT->>DI: next_batch()
        DI-->>MT: batch
        MT->>NN: train(batch)
        NN-->>MT: loss
        MT-->>ST: progress
    end
    
    ST->>ST: finalize_training()
    ST-->>User: trained model
```

Key aspects of training:
- Content and style images are processed in batches
- The model learns to transform content images to match style characteristics
- Training progress is tracked through loss metrics

Sources: [src/toolkits/style_transfer/style_transfer.cpp:699-913](), [src/toolkits/style_transfer/st_model_trainer.cpp:112-139]()

## Inference (Stylization)

The inference process applies learned styles to new content images.

```mermaid
sequenceDiagram
    participant User
    participant ST as style_transfer
    participant DI as data_iterator
    participant MT as ModelTrainer
    participant NN as Neural Network
    
    User->>ST: stylize(images, style_idx)
    ST->>ST: perform_predict()
    ST->>DI: create_iterator()
    ST->>MT: AsInferenceBatchPublisher()
    
    loop For each batch
        MT->>DI: next_batch()
        DI-->>MT: batch
        MT->>NN: predict(batch)
        NN-->>MT: stylized images
        MT-->>ST: processed results
    end
    
    ST-->>User: stylized images
```

Inference features:
- Support for applying single or multiple styles
- Maintaining the original image dimensions
- Batch processing for efficiency

Sources: [src/toolkits/style_transfer/style_transfer.cpp:545-680](), [src/toolkits/style_transfer/st_model_trainer.cpp:141-162]()

## Configuration Parameters

The style transfer model has several configurable parameters:

| Parameter | Description | Default | 
|-----------|-------------|---------|
| `batch_size` | Number of images per training iteration | 1 |
| `max_iterations` | Maximum training iterations | Auto-calculated based on styles |
| `image_width` | Width of input images during training | 256 |
| `image_height` | Height of input images during training | 256 |
| `num_styles` | Number of styles in the model | Count of style images |
| `model` | Neural network architecture | "resnet-16" |
| `content_feature` | Name of the content image column | "image" |
| `style_feature` | Name of the style image column | "image" |

Additional advanced parameters control training details such as learning rate, loss weights, and augmentation options.

Sources: [src/python/turicreate/toolkits/style_transfer/style_transfer.py:45-233](), [src/toolkits/style_transfer/style_transfer.cpp:283-325]()

## CoreML Export

The style transfer model can be exported to CoreML format for deployment on iOS and macOS applications.

```mermaid
flowchart LR
    subgraph "Style Transfer Model"
        ModelWeights["Model Weights"]
        Config["Configuration"]
    end
    
    subgraph "CoreML Export"
        ExportFunc["export_to_coreml()"]
        ModelSpec["model_spec"]
        MLModel["MLModelWrapper"]
    end
    
    subgraph "Deployment"
        CoreMLModel["CoreML Model (.mlmodel)"]
        AppleDevices["iOS/macOS Applications"]
    end
    
    ModelWeights --> ExportFunc
    Config --> ExportFunc
    ExportFunc --> ModelSpec
    ModelSpec --> MLModel
    MLModel --> CoreMLModel
    CoreMLModel --> AppleDevices
```

The exported model:
- Takes a content image and style index as input
- Produces a stylized image as output
- Can support flexible input image dimensions
- Includes metadata about the model configuration

Sources: [src/python/turicreate/toolkits/style_transfer/style_transfer.py:288-325](), [src/toolkits/style_transfer/style_transfer.cpp:915-957]()

## Compute Context and Backend

The style transfer system can leverage different compute backends depending on the platform.

```mermaid
graph TD
    StyleTransfer["style_transfer"] --> CreateContext["create_compute_context()"]
    
    CreateContext --> CheckMPS{"Has MPS?"}
    CheckMPS -->|Yes| MPS["MPS Compute Context"]
    CheckMPS -->|No| TF["TensorFlow Compute Context"]
    
    MPS --> MPSBackend["MPS Model Backend"]
    TF --> TFBackend["TensorFlow Model Backend"]
    
    MPSBackend --> ModelOps["Model Operations"]
    TFBackend --> ModelOps
```

Key features:
- Automatic selection of the best available backend
- MPS (Metal Performance Shaders) on macOS with capable hardware
- TensorFlow as a fallback on other platforms

Sources: [src/toolkits/style_transfer/style_transfer.cpp:394-408]()

## Python Interface

The Python API provides a user-friendly interface to the style transfer functionality.

```mermaid
classDiagram
    class StyleTransfer {
        +export_coreml(filename, image_shape)
        +stylize(images, style)
        +get_styles(style)
        +__str__()
        +__repr__()
    }
    
    class create {
        <<function>>
    }
    
    create --> StyleTransfer
```

The Python interface enables:
- Easy model creation with custom parameters
- Stylizing images with one or multiple styles
- Accessing the style images used for training
- Exporting models to CoreML format

Sources: [src/python/turicreate/toolkits/style_transfer/style_transfer.py:246-516]()

## Usage Examples

### Creating a Model

```python
# Load datasets
content_dataset = turicreate.image_analysis.load_images('content_images/')
style_dataset = turicreate.image_analysis.load_images('style_images/')

# Train a style transfer model
model = turicreate.style_transfer.create(
    style_dataset, 
    content_dataset,
    max_iterations=10000,
    batch_size=4
)
```

### Stylizing Images

```python
# Apply a single style
stylized_image = model.stylize(content_image, style=0)

# Apply multiple styles
stylized_images = model.stylize(content_image, style=[0, 1, 2])

# Apply all styles to an image collection
stylized_collection = model.stylize(image_collection)
```

### Exporting to CoreML

```python
# Export with fixed input size
model.export_coreml('StyleTransfer.mlmodel')

# Export with flexible input size
model.export_coreml('StyleTransfer.mlmodel', include_flexible_shape=True)
```

Sources: [src/python/turicreate/toolkits/style_transfer/style_transfer.py:107-123](), [src/python/turicreate/toolkits/style_transfer/style_transfer.py:327-448]()

## Model Architecture

The default style transfer model uses a ResNet-16 architecture:

```mermaid
graph TD
    Input["Input Content Image"] --> Conv0["Encoder Conv0"]
    Conv0 --> Conv1["Encoder Conv1"]
    Conv1 --> Conv2["Encoder Conv2"]
    
    Conv2 --> Res0["Residual Block 0"]
    Res0 --> Res1["Residual Block 1"]
    Res1 --> Res2["Residual Block 2"]
    Res2 --> Res3["Residual Block 3"]
    Res3 --> Res4["Residual Block 4"]
    
    StyleIdx["Style Index"] --> Res0
    StyleIdx --> Res1
    StyleIdx --> Res2
    StyleIdx --> Res3
    StyleIdx --> Res4
    
    Res4 --> DeConv3["Decoder Conv3"]
    DeConv3 --> DeConv4["Decoder Conv4"]
    DeConv4 --> Conv5["Output Conv5"]
    
    Conv5 --> Output["Stylized Output Image"]
```

The architecture consists of:
- Encoder layers that extract features from the content image
- Residual blocks that transform the features based on the selected style
- Decoder layers that generate the stylized output image

During training, a VGG-16 network is used as a reference to compute content and style loss components.

Sources: [src/toolkits/style_transfer/st_resnet16_model_trainer.hpp:34-69](), [src/toolkits/style_transfer/st_resnet16_model_trainer.cpp:23-110]()

## Summary

The Style Transfer module in Turi Create provides a powerful yet easy-to-use solution for applying artistic styles to images. Its key features include:

- Training on multiple styles in a single model
- Applying styles to new content images efficiently
- Exporting models for deployment on Apple devices
- Automatic hardware acceleration when available

The implementation combines a ResNet-based neural network architecture with an intuitive Python API to make neural style transfer accessible to developers without deep learning expertise.

---

# Page: Drawing Classification

# Drawing Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/python/turicreate/test/test_audio_functionality.py](src/python/turicreate/test/test_audio_functionality.py)
- [src/python/turicreate/test/test_drawing_classifier.py](src/python/turicreate/test/test_drawing_classifier.py)
- [src/python/turicreate/toolkits/_image_feature_extractor.py](src/python/turicreate/toolkits/_image_feature_extractor.py)
- [src/python/turicreate/toolkits/_tf_utils.py](src/python/turicreate/toolkits/_tf_utils.py)
- [src/python/turicreate/toolkits/activity_classifier/_tf_model_architecture.py](src/python/turicreate/toolkits/activity_classifier/_tf_model_architecture.py)
- [src/python/turicreate/toolkits/drawing_classifier/_tf_drawing_classifier.py](src/python/turicreate/toolkits/drawing_classifier/_tf_drawing_classifier.py)
- [src/python/turicreate/toolkits/drawing_classifier/drawing_classifier.py](src/python/turicreate/toolkits/drawing_classifier/drawing_classifier.py)
- [src/python/turicreate/toolkits/object_detector/_tf_image_augmenter.py](src/python/turicreate/toolkits/object_detector/_tf_image_augmenter.py)
- [src/python/turicreate/toolkits/object_detector/_tf_model_architecture.py](src/python/turicreate/toolkits/object_detector/_tf_model_architecture.py)
- [src/python/turicreate/toolkits/sound_classifier/_audio_feature_extractor.py](src/python/turicreate/toolkits/sound_classifier/_audio_feature_extractor.py)
- [src/python/turicreate/toolkits/sound_classifier/_tf_sound_classifier.py](src/python/turicreate/toolkits/sound_classifier/_tf_sound_classifier.py)
- [src/python/turicreate/toolkits/sound_classifier/sound_classifier.py](src/python/turicreate/toolkits/sound_classifier/sound_classifier.py)
- [src/python/turicreate/toolkits/style_transfer/_tf_model_architecture.py](src/python/turicreate/toolkits/style_transfer/_tf_model_architecture.py)
- [src/toolkits/drawing_classifier/dc_data_iterator.cpp](src/toolkits/drawing_classifier/dc_data_iterator.cpp)
- [src/toolkits/drawing_classifier/dc_data_iterator.hpp](src/toolkits/drawing_classifier/dc_data_iterator.hpp)
- [src/toolkits/drawing_classifier/drawing_classifier.cpp](src/toolkits/drawing_classifier/drawing_classifier.cpp)
- [src/toolkits/drawing_classifier/drawing_classifier.hpp](src/toolkits/drawing_classifier/drawing_classifier.hpp)
- [test/unity/toolkits/drawing_classifier/CMakeLists.txt](test/unity/toolkits/drawing_classifier/CMakeLists.txt)
- [test/unity/toolkits/drawing_classifier/dc_data_utils.hpp](test/unity/toolkits/drawing_classifier/dc_data_utils.hpp)
- [test/unity/toolkits/drawing_classifier/dc_mock_interface.hpp](test/unity/toolkits/drawing_classifier/dc_mock_interface.hpp)
- [test/unity/toolkits/drawing_classifier/test_dc_data_iterator.cxx](test/unity/toolkits/drawing_classifier/test_dc_data_iterator.cxx)
- [test/unity/toolkits/drawing_classifier/test_dc_evaluation.cxx](test/unity/toolkits/drawing_classifier/test_dc_evaluation.cxx)
- [test/unity/toolkits/drawing_classifier/test_dc_prediction.cxx](test/unity/toolkits/drawing_classifier/test_dc_prediction.cxx)
- [test/unity/toolkits/drawing_classifier/test_dc_serialization.cxx](test/unity/toolkits/drawing_classifier/test_dc_serialization.cxx)
- [test/unity/toolkits/drawing_classifier/test_drawing_classifier.cxx](test/unity/toolkits/drawing_classifier/test_drawing_classifier.cxx)

</details>



This document describes the Drawing Classification system in Turi Create, which provides functionality for training models that can recognize hand-drawn sketches. The system supports both bitmap-based and stroke-based drawing inputs and can be used to classify drawings into different categories.

## Overview

Drawing Classification is a specialized machine learning task for recognizing hand-drawn sketches. The system provides an end-to-end pipeline from data preprocessing to model training, evaluation, and deployment. It uses a convolutional neural network architecture optimized for processing drawing inputs.

### Key Features

- Supports both bitmap-based drawings (images) and stroke-based drawings (vector)
- Pre-trained models available through warm start options
- Exports to Core ML for deployment on Apple platforms
- Easy-to-use Python API for training and inference

## System Architecture

### Model Architecture

The Drawing Classifier uses a convolutional neural network architecture as shown below:

```mermaid
graph TD
    subgraph "Neural Network Architecture"
        Input["Input Drawing (28x28x1)"] --> Conv1["drawing_conv0 (Conv 3x3, 16 filters)"]
        Conv1 --> Relu1["drawing_relu0 (ReLU)"]
        Relu1 --> Pool1["drawing_pool0 (MaxPool 2x2)"]
        
        Pool1 --> Conv2["drawing_conv1 (Conv 3x3, 32 filters)"]
        Conv2 --> Relu2["drawing_relu1 (ReLU)"]
        Relu2 --> Pool2["drawing_pool1 (MaxPool 2x2)"]
        
        Pool2 --> Conv3["drawing_conv2 (Conv 3x3, 64 filters)"]
        Conv3 --> Relu3["drawing_relu2 (ReLU)"]
        Relu3 --> Pool3["drawing_pool2 (MaxPool 2x2)"]
        
        Pool3 --> Flatten["drawing_flatten0"]
        Flatten --> Dense1["drawing_dense0 (128 units)"]
        Dense1 --> Relu4["drawing_dense0_relu (ReLU)"]
        Relu4 --> Dense2["drawing_dense1 (num_classes units)"]
        Dense2 --> Softmax["Softmax"]
    end
```

Sources: [src/toolkits/drawing_classifier/drawing_classifier.cpp:104-240](). This architecture is defined in the `init_model` method.

### System Components

The Drawing Classification system consists of several interacting components:

```mermaid
graph TD
    subgraph "Python API Layer"
        PythonAPI["DrawingClassifier Python Class"]
    end
    
    subgraph "C++ Implementation"
        CPPModel["drawing_classifier C++ Class"]
        DataIterator["data_iterator"]
        ModelSpec["model_spec"]
    end
    
    subgraph "TensorFlow Backend"
        TFModel["DrawingClassifierTensorFlowModel"]
        GPU["GPU Policy"]
        TFSession["TensorFlow Session"]
    end
    
    PythonAPI --> CPPModel
    CPPModel --> DataIterator
    CPPModel --> ModelSpec
    CPPModel --> TFModel
    TFModel --> GPU
    TFModel --> TFSession
```

Sources: 
- [src/python/turicreate/toolkits/drawing_classifier/drawing_classifier.py:207-446]()
- [src/toolkits/drawing_classifier/drawing_classifier.cpp:23-97]()
- [src/python/turicreate/toolkits/drawing_classifier/_tf_drawing_classifier.py:22-266]()

## Data Handling

### Input Formats

The Drawing Classifier supports two types of input:

1. **Bitmap-based drawings**: Grayscale images of any size (will be resized to 28x28)
2. **Stroke-based drawings**: Vector representations of drawings in a specific format:
   - List of strokes
   - Each stroke is a list of points in drawing order
   - Each point is a dictionary with "x" and "y" coordinates

### Data Preprocessing

For stroke-based input, the system converts the vector representation to a bitmap using the `draw_strokes` utility function. All images are then resized to 28x28 pixels with 1 channel (grayscale) and normalized to the range [0, 1].

```mermaid
graph LR
    subgraph "Data Preprocessing"
        StrokeBased["Stroke-based Drawing\n(Vector Format)"] --> ConvertToBitmap["draw_strokes()"]
        ConvertToBitmap --> Bitmap["Bitmap\n(28x28 Grayscale)"]
        BitmapInput["Bitmap-based Drawing\n(Image)"] --> Resize["Resize to 28x28"]
        Resize --> Bitmap
        Bitmap --> Normalize["Normalize (0-1)"]
        Normalize --> ProcessedData["Processed Data"]
    end
```

Sources: 
- [src/toolkits/drawing_classifier/dc_data_iterator.cpp:30-38]()
- [src/python/turicreate/toolkits/drawing_classifier/drawing_classifier.py:305-307]()

## Training Process

### Training Loop

The training process follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant DrawingClassifier
    participant DataIterator
    participant TFModel as "TensorFlow Model"
    
    User->>DrawingClassifier: create(data, target, feature)
    DrawingClassifier->>DataIterator: Create and initialize data
    DrawingClassifier->>TFModel: Initialize model
    
    loop For max_iterations
        DrawingClassifier->>DataIterator: Get next batch
        DataIterator-->>DrawingClassifier: Batch of drawings and labels
        DrawingClassifier->>TFModel: train(batch)
        TFModel-->>DrawingClassifier: Loss and outputs
        DrawingClassifier->>DrawingClassifier: Update metrics
    end
    
    User->>DrawingClassifier: Model trained for use
```

Sources: 
- [src/toolkits/drawing_classifier/drawing_classifier.cpp:517-625]()
- [src/python/turicreate/toolkits/drawing_classifier/drawing_classifier.py:56-204]()

### Key Parameters

The Drawing Classifier accepts several important training parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `batch_size` | 256 | Number of drawings per training step |
| `max_iterations` | 500 | Maximum number of epochs over the data |
| `random_seed` | None | Seed for reproducible results |
| `warm_start` | "auto" | Pre-trained model to start from |
| `verbose` | True | Whether to print progress updates |

Sources: [src/toolkits/drawing_classifier/drawing_classifier.cpp:243-277]()

### Warm Start Options

The Drawing Classifier supports warm starting from pre-trained models:

- `"auto"`: Uses `quickdraw_245_v0`
- `"quickdraw_245_v0"`: Model trained on 245 of the 345 classes from Quick, Draw! dataset
- `None`: No warm start (train from scratch)

Sources: [src/python/turicreate/toolkits/drawing_classifier/drawing_classifier.py:100-109]()

## Inference and Prediction

### Prediction Types

The model supports different output formats through the `output_type` parameter:

- `"class"`: Returns the predicted class label
- `"probability"`: Returns the probability of the true class (binary classification only)
- `"probability_vector"`: Returns probability for each class

```mermaid
graph TD
    Model["Drawing Classifier Model"] --> Input["Input Drawing"]
    Input --> Inference["Forward Pass"]
    Inference --> RawOutput["Raw Output (Logits)"]
    RawOutput --> Softmax["Softmax"]
    Softmax --> ProbVector["Probability Vector"]
    
    ProbVector --> |output_type="probability_vector"| ProbVectorOut["Class Probabilities"]
    ProbVector --> |output_type="class"| ArgMax["Argmax"]
    ArgMax --> ClassLabel["Class Label"]
    ProbVector --> |output_type="probability" & binary| BinProb["Probability of True Class"]
```

Sources: 
- [src/toolkits/drawing_classifier/drawing_classifier.cpp:808-860]()
- [src/python/turicreate/toolkits/drawing_classifier/drawing_classifier.py:277-340]()

### Top-K Predictions

For multi-class problems, you can get top-K predictions using the `predict_topk` method:

```python
top_predictions = model.predict_topk(data, k=3, output_type="probability")
```

This returns an SFrame with columns:
- `id`: Index of the example
- `class`: Class label
- `probability` or `rank`: Probability or rank of the prediction

Sources: [src/toolkits/drawing_classifier/drawing_classifier.cpp:862-946]()

## Model Evaluation

The Drawing Classifier provides comprehensive evaluation metrics:

- Accuracy
- Precision
- Recall
- F1 score
- Confusion matrix
- ROC curve

```python
results = model.evaluate(test_data)
```

The evaluation results include both class-level metrics and overall model performance.

Sources: [src/toolkits/drawing_classifier/drawing_classifier.cpp:948-967]()

## Export to Core ML

The model can be exported to Core ML format for deployment on Apple platforms:

```python
model.export_coreml("MyDrawingClassifier.mlmodel")
```

The exported model contains:
- Model metadata (version, creation info)
- Neural network architecture
- Class labels
- Training parameters

Sources: 
- [src/toolkits/drawing_classifier/drawing_classifier.cpp:968-1023]()
- [src/python/turicreate/toolkits/drawing_classifier/drawing_classifier.py:256-275]()

## Implementation Details

### TensorFlow Implementation

The model's neural network is implemented using TensorFlow. The `DrawingClassifierTensorFlowModel` class handles:

1. Building the network architecture
2. Managing training and inference
3. Converting between TensorFlow and Core ML weight formats

Sources: [src/python/turicreate/toolkits/drawing_classifier/_tf_drawing_classifier.py:22-266]()

### Data Iterator

The data iterator provides batches of processed data for training and inference:

1. Converts input drawings to the standard format (28x28 grayscale)
2. Manages shuffling and batching
3. Handles class label encoding/decoding

Sources: 
- [src/toolkits/drawing_classifier/dc_data_iterator.cpp:21-175]()
- [src/toolkits/drawing_classifier/dc_data_iterator.hpp:18-342]()

## Usage Examples

### Basic Training Example

```python
import turicreate as tc

# Load data
data = tc.SFrame('drawing_data.sframe')

# Create model
model = tc.drawing_classifier.create(data, 
                                    target='label', 
                                    feature='drawing',
                                    max_iterations=200)

# Make predictions
predictions = model.predict(test_data)

# Export to Core ML
model.export_coreml('DrawingClassifier.mlmodel')
```

### Working with Stroke-Based Drawings

```python
# Stroke-based drawing example
stroke_drawing = [
    # First stroke
    [{'x': 10, 'y': 20}, {'x': 15, 'y': 25}, {'x': 20, 'y': 30}],
    # Second stroke
    [{'x': 30, 'y': 40}, {'x': 35, 'y': 45}]
]

# Convert to bitmap for visualization
bitmap = tc.drawing_classifier.util.draw_strokes(stroke_drawing)
```

Sources: [src/python/turicreate/toolkits/drawing_classifier/drawing_classifier.py:138-204]()

## Conclusion

The Drawing Classification system in Turi Create provides a comprehensive solution for recognizing hand-drawn sketches. It supports both bitmap and stroke-based inputs, offers pre-trained models for quick start, and provides easy export to Core ML for deployment on Apple platforms.

---

# Page: Time Series Analysis

# Time Series Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/python/doc/source/turicreate.toolkits.image_analysis.rst](src/python/doc/source/turicreate.toolkits.image_analysis.rst)
- [src/python/turicreate/test/test_activity_classifier.py](src/python/turicreate/test/test_activity_classifier.py)
- [src/python/turicreate/test/test_image_classifier.py](src/python/turicreate/test/test_image_classifier.py)
- [src/python/turicreate/test/test_image_similarity.py](src/python/turicreate/test/test_image_similarity.py)
- [src/python/turicreate/test/test_one_shot_object_detector.py](src/python/turicreate/test/test_one_shot_object_detector.py)
- [src/python/turicreate/toolkits/_data_zoo.py](src/python/turicreate/toolkits/_data_zoo.py)
- [src/python/turicreate/toolkits/_internal_utils.py](src/python/turicreate/toolkits/_internal_utils.py)
- [src/python/turicreate/toolkits/_model.py](src/python/turicreate/toolkits/_model.py)
- [src/python/turicreate/toolkits/_tf_model.py](src/python/turicreate/toolkits/_tf_model.py)
- [src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py](src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py)
- [src/python/turicreate/toolkits/image_analysis/__init__.py](src/python/turicreate/toolkits/image_analysis/__init__.py)
- [src/python/turicreate/toolkits/image_analysis/image_analysis.py](src/python/turicreate/toolkits/image_analysis/image_analysis.py)
- [src/python/turicreate/toolkits/image_classifier/image_classifier.py](src/python/turicreate/toolkits/image_classifier/image_classifier.py)
- [src/python/turicreate/toolkits/image_similarity/image_similarity.py](src/python/turicreate/toolkits/image_similarity/image_similarity.py)
- [src/python/turicreate/toolkits/one_shot_object_detector/one_shot_object_detector.py](src/python/turicreate/toolkits/one_shot_object_detector/one_shot_object_detector.py)
- [src/python/turicreate/toolkits/one_shot_object_detector/util/_augmentation.py](src/python/turicreate/toolkits/one_shot_object_detector/util/_augmentation.py)
- [src/python/turicreate/toolkits/one_shot_object_detector/util/_error_handling.py](src/python/turicreate/toolkits/one_shot_object_detector/util/_error_handling.py)

</details>



This page provides an overview of the time series analysis capabilities in Turi Create, focusing on how to analyze and model sequential data across time. For specific information about activity classification using time series data, see [Activity Classification](#4.2.1).

## Overview

Turi Create's time series analysis system enables you to build models that recognize patterns in sequential data. The primary application is the classification of activities based on sensor data, commonly collected from mobile devices or wearables. These models can be trained on labeled data and deployed to Apple devices through Core ML.

```mermaid
flowchart TD
    subgraph "Time Series Analysis Components"
        TimeSeriesData["Time Series Data"]
        PreProcessing["Data Preprocessing"]
        ActivityClassifier["Activity Classifier"]
        ModelEvaluation["Model Evaluation"]
        CoreMLExport["Core ML Export"]
    end

    TimeSeriesData --> PreProcessing
    PreProcessing --> ActivityClassifier
    ActivityClassifier --> ModelEvaluation
    ActivityClassifier --> CoreMLExport
    CoreMLExport --> AppleDevices["iOS/macOS Deployment"]
```

Sources: [src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py:1-38](), [src/python/turicreate/test/test_activity_classifier.py:97-193]()

## Data Structure and Format

Time series data in Turi Create is organized into **sessions**, where each session contains a sequence of measurements recorded over time. This format is particularly well-suited for sensor data analysis.

### Key Concepts

| Concept | Description |
|---------|-------------|
| Session | A continuous sequence of data points, typically from a single recording session |
| Session ID | Unique identifier that groups data points into sessions |
| Features | Input measurements (e.g., accelerometer readings) |
| Target | The activity or state to be predicted (e.g., "walking", "running") |
| Prediction Window | Number of time units between predictions |

### Data Format Example

```
+-------------+------------------+------------------+------------------+---------------+
| session_id  | accelerometer_x  | accelerometer_y  | accelerometer_z  | activity      |
+-------------+------------------+------------------+------------------+---------------+
| 0           | 0.1              | 0.5              | 0.01             | walk          |
| 0           | 0.2              | 0.4              | 0.01             | walk          |
| 0           | 0.3              | 0.3              | 0.02             | run           |
| 1           | 0.4              | 0.2              | 0.02             | swim          |
| 1           | 0.5              | 0.1              | 0.01             | swim          |
+-------------+------------------+------------------+------------------+---------------+
```

Sources: [src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py:40-95](), [src/python/turicreate/test/test_activity_classifier.py:23-65]()

## Activity Classifier

The `ActivityClassifier` is the main model class for time series analysis in Turi Create. It is designed to classify activities based on sensor data organized into sessions.

```mermaid
classDiagram
    class ActivityClassifier {
        +__init__(model_proxy, name)
        +predict(dataset, output_type, output_frequency)
        +evaluate(dataset, metric)
        +predict_topk(dataset, output_type, k, output_frequency)
        +classify(dataset, output_frequency)
        +export_coreml(filename)
        -_get_summary_struct()
    }
    
    class Model {
        +save(location)
        +summary(output)
    }
    
    Model <|-- ActivityClassifier
```

### Creating an Activity Classifier

```python
model = tc.activity_classifier.create(
    dataset,           # SFrame with time series data
    session_id,        # Column name with session identifiers
    target,            # Column name with activity labels
    features,          # List of feature column names
    prediction_window  # Number of time units between predictions
)
```

This function trains a model to classify activities based on patterns in the input features. The `prediction_window` parameter is crucial as it determines the granularity of predictions.

Sources: [src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py:27-201](), [src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py:213-270]()

## Data Flow Architecture

The activity classifier uses a neural network-based approach to process time series data. The model architecture is designed to handle the sequential nature of the data and make predictions at regular intervals.

```mermaid
flowchart TD
    Data["Time Series Data\n(SFrame)"] --> Features["Feature Extraction"]
    Features --> Sessions["Session Organization"]
    Sessions --> ChunkingByWindow["Chunking by Prediction Window"]
    ChunkingByWindow --> NeuralNetwork["Neural Network"]
    NeuralNetwork --> Predictions["Activity Predictions"]
    
    subgraph "Model Training"
        NeuralNetwork --> Loss["Loss Calculation"] 
        Loss --> Optimizer["Optimizer"]
        Optimizer --> UpdateWeights["Update Model Weights"]
        UpdateWeights --> NeuralNetwork
    end
```

Sources: [src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py:176-201](), [src/python/turicreate/test/test_activity_classifier.py:398-457]()

## Model Evaluation and Metrics

The activity classifier provides several methods for evaluating model performance:

| Method | Description |
|--------|-------------|
| `evaluate` | Evaluate model performance on a test dataset |
| `predict` | Generate predictions for new data |
| `predict_topk` | Generate top-k predictions with confidence scores |
| `classify` | Generate predictions with confidence scores |

### Evaluation Metrics

* Accuracy: Overall classification accuracy
* Precision: Precision score (macro average)
* Recall: Recall score (macro average)
* F1 Score: F1 score (macro average)
* Confusion Matrix: Counts of prediction/true label combinations
* ROC Curve: Receiver operating characteristic curve

Sources: [src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py:374-419](), [src/python/turicreate/test/test_activity_classifier.py:472-614]()

## Prediction and Inference

The activity classifier makes predictions at intervals specified by the `prediction_window` parameter. It can generate predictions in different formats:

### Prediction Types

* Class labels: Returns the most likely activity for each prediction window
* Probability vectors: Returns probability distributions over all possible activities
* Top-k predictions: Returns the k most likely activities with their probabilities

### Output Frequency Options

* Per window: One prediction for each `prediction_window` rows in the data
* Per row: Predictions repeated to match the number of rows in the input data

Sources: [src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py:276-365](), [src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py:421-485]()

## Model Deployment with Core ML

One of the key features of the activity classifier is its ability to be exported to Core ML format for deployment on Apple devices.

```mermaid
flowchart LR
    subgraph "Turi Create"
        TCModel["Activity Classifier"]
    end
    
    subgraph "Core ML"
        CoreMLModel["Core ML Model"]
        CoreMLFeatureExtractor["Feature Extractor"]
        CoreMLClassifier["Activity Classifier"]
        CoreMLState["State Management"]
    end
    
    subgraph "iOS/macOS Application"
        AppCode["Swift/Objective-C Code"]
        ModelPrediction["Activity Predictions"]
    end
    
    TCModel --> |"export_coreml()"| CoreMLModel
    CoreMLModel --> CoreMLFeatureExtractor
    CoreMLFeatureExtractor --> CoreMLClassifier
    CoreMLClassifier --> CoreMLState
    CoreMLState --> |"Feedback Loop"| CoreMLFeatureExtractor
    
    CoreMLModel --> AppCode
    AppCode --> ModelPrediction
```

### Core ML Export

```python
model.export_coreml('ActivityClassifier.mlmodel')
```

The exported Core ML model:
* Takes streaming sensor data as input
* Outputs activity predictions at intervals determined by the prediction window
* Maintains internal state between predictions to handle the sequential nature of the data
* Can be integrated into iOS and macOS applications

Sources: [src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py:255-274](), [src/python/turicreate/test/test_activity_classifier.py:484-579]()

## Use Cases and Examples

### Example: Activity Recognition from Accelerometer Data

```python
import turicreate as tc

# Load data with accelerometer readings and activity labels
data = tc.SFrame({
    'accelerometer_x': [0.1, 0.2, 0.3, 0.4, 0.5] * 10,
    'accelerometer_y': [0.5, 0.4, 0.3, 0.2, 0.1] * 10,
    'accelerometer_z': [0.01, 0.01, 0.02, 0.02, 0.01] * 10,
    'session_id': [0, 0, 0] * 10 + [1, 1] * 10,
    'activity': ['walk', 'run', 'run'] * 10 + ['swim', 'swim'] * 10
})

# Create and train the activity classifier
model = tc.activity_classifier.create(
    data,
    session_id='session_id',
    target='activity',
    features=['accelerometer_x', 'accelerometer_y', 'accelerometer_z'],
    prediction_window=10
)

# Make predictions
predictions = model.predict(data)

# Export to Core ML
model.export_coreml('ActivityClassifier.mlmodel')
```

Sources: [src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py:102-137]()

## Best Practices and Considerations

### Data Preparation
* Ensure data is properly segmented into sessions
* Make sure each session has a unique identifier
* Consider appropriate sampling rates and prediction windows

### Model Training
* Use a validation set to monitor overfitting
* Adjust the prediction window based on the activity granularity needed
* Consider the number of training iterations based on dataset size

### Deployment
* Test the Core ML model on target devices before production
* Consider battery impact for continuous monitoring applications
* Handle edge cases for the first prediction window

Sources: [src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py:67-95](), [src/python/turicreate/test/test_activity_classifier.py:260-381]()

## System Integration

The Time Series Analysis system integrates with other components of Turi Create as shown in the diagram below:

```mermaid
flowchart TD
    subgraph "Core Data Structures"
        SFrame["SFrame/SArray"]
        Session["Session Data"]
    end
    
    subgraph "Time Series Analysis"
        ActivityClassifier["Activity Classifier"]
        DataPreprocessing["Data Preprocessing"]
        ModelEvaluation["Model Evaluation"]
    end
    
    subgraph "Model Deployment"
        CoreMLExport["Core ML Export"]
        AppleDevices["iOS/macOS Applications"]
    end
    
    subgraph "Compute Backends"
        TensorFlow["TensorFlow"]
        MPS["Metal Performance Shaders"]
        MLCompute["ML Compute"]
    end
    
    SFrame --> DataPreprocessing
    Session --> DataPreprocessing
    DataPreprocessing --> ActivityClassifier
    ActivityClassifier --> ModelEvaluation
    ActivityClassifier --> CoreMLExport
    CoreMLExport --> AppleDevices
    
    ActivityClassifier --> TensorFlow
    ActivityClassifier --> MPS
    ActivityClassifier --> MLCompute
```

Sources: [src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py:183-201](), [src/python/turicreate/toolkits/_model.py:98-196]()

## Related Resources

* For model storage and retrieval: [Model](#2)
* For deployment to Apple devices: [Core ML Export](#5.1)
* For specific applications to activity data: [Activity Classification](#4.2.1)

---

# Page: Activity Classification

# Activity Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [src/core/util/std/is_detected.hpp](src/core/util/std/is_detected.hpp)
- [src/ml/neural_net/CoreImageImage.hpp](src/ml/neural_net/CoreImageImage.hpp)
- [src/ml/neural_net/Image.hpp](src/ml/neural_net/Image.hpp)
- [src/ml/neural_net/Image_Portable.cpp](src/ml/neural_net/Image_Portable.cpp)
- [src/toolkits/activity_classification/ac_data_iterator.cpp](src/toolkits/activity_classification/ac_data_iterator.cpp)
- [src/toolkits/activity_classification/ac_data_iterator.hpp](src/toolkits/activity_classification/ac_data_iterator.hpp)
- [src/toolkits/activity_classification/activity_classifier.cpp](src/toolkits/activity_classification/activity_classifier.cpp)
- [src/toolkits/activity_classification/activity_classifier.hpp](src/toolkits/activity_classification/activity_classifier.hpp)
- [src/toolkits/activity_classification/class_registrations.cpp](src/toolkits/activity_classification/class_registrations.cpp)
- [src/toolkits/drawing_classifier/CMakeLists.txt](src/toolkits/drawing_classifier/CMakeLists.txt)
- [src/toolkits/drawing_classifier/class_registrations.cpp](src/toolkits/drawing_classifier/class_registrations.cpp)
- [src/toolkits/drawing_classifier/class_registrations.hpp](src/toolkits/drawing_classifier/class_registrations.hpp)
- [test/unity/toolkits/CMakeLists.txt](test/unity/toolkits/CMakeLists.txt)
- [test/unity/toolkits/activity_classifier/CMakeLists.txt](test/unity/toolkits/activity_classifier/CMakeLists.txt)
- [test/unity/toolkits/activity_classifier/test_activity_classifier.cxx](test/unity/toolkits/activity_classifier/test_activity_classifier.cxx)
- [test/unity/toolkits/coreml_export/CMakeLists.txt](test/unity/toolkits/coreml_export/CMakeLists.txt)

</details>



This document describes the Activity Classification toolkit in Turi Create, which allows classification of time series data from sensors into different activities or behaviors. This toolkit is particularly useful for applications like fitness tracking, gesture recognition, and human activity monitoring. For details on other machine learning capabilities, see [Machine Learning Toolkits](#4).

## Purpose and Overview

The Activity Classification system is designed to process time-series data organized in sessions (e.g., data from a single user during a continuous recording period). It uses a neural network architecture combining convolutional layers and LSTM (Long Short-Term Memory) layers to classify segments of sensor data into predefined activity categories.

Key capabilities include:
- Processing sensor data streams organized in sessions
- Automatic feature learning from raw sensor data
- Classification of activities with temporal context
- Export to CoreML for on-device inference on Apple platforms

Sources: [src/toolkits/activity_classification/activity_classifier.hpp:20-307](), [src/toolkits/activity_classification/activity_classifier.cpp:26-754]()

## System Architecture

The Activity Classification toolkit is part of Turi Create's machine learning toolkits, specifically focused on time series analysis:

```mermaid
graph TD
    subgraph "Turi Create Framework"
        DataStructures["Data Structures (SFrame/SArray)"]
        ComputeBackends["Compute Backends"]
        MLToolkits["ML Toolkits"]
        CoreMLExport["CoreML Export"]
    end
    
    subgraph "ML Toolkits"
        CV["Computer Vision"]
        TimeSeries["Time Series"]
        Audio["Audio Analysis"]
        NeuralNet["Neural Networks"]
    end
    
    subgraph "Time Series"
        AC["activity_classifier"]
    end
    
    DataStructures --> MLToolkits
    ComputeBackends --> MLToolkits
    MLToolkits --> CoreMLExport
    MLToolkits --> CV
    MLToolkits --> TimeSeries
    MLToolkits --> Audio
    MLToolkits --> NeuralNet
    TimeSeries --> AC
```

Sources: [src/toolkits/activity_classification/activity_classifier.hpp:21-22](), [src/toolkits/activity_classification/activity_classifier.cpp:25-43]()

### Core Components

The Activity Classification system consists of these core components:

```mermaid
classDiagram
    class ml_model_base
    class activity_classifier {
        -model_spec* nn_spec_
        -compute_context* training_compute_context_
        -model_backend* training_model_
        -data_iterator* training_data_iterator_
        -data_iterator* validation_data_iterator_
        +train(data, target, session_id, validation_data, opts)
        +predict(data, output_type)
        +classify(data, output_frequency)
        +predict_topk(data, output_type, k, output_frequency)
        +evaluate(data, metric)
        +export_to_coreml(filename, description, user_defined)
    }
    class data_iterator {
        <<interface>>
        +batch next_batch(batch_size)
        +bool has_next_batch()
        +void reset()
    }
    class simple_data_iterator {
        -preprocessed_data data_
        -size_t num_samples_per_prediction_
        -size_t num_predictions_per_chunk_
        +batch next_batch(batch_size)
    }
    
    ml_model_base <|-- activity_classifier
    data_iterator <|.. simple_data_iterator
    activity_classifier --> data_iterator : uses
```

Sources: [src/toolkits/activity_classification/activity_classifier.hpp:21-305](), [src/toolkits/activity_classification/ac_data_iterator.hpp:24-209]()

## Data Processing Pipeline

The Activity Classification system processes time series data through a multi-stage pipeline:

```mermaid
flowchart LR
    RawData["Raw Sensor Data\n(SFrame)"] --> DataPrep["Data Preparation\n_activity_classifier_prepare_data()"]
    DataPrep --> DataIterator["data_iterator\nOrganizes data into batches"]
    DataIterator --> FeatureProcessing["Feature Processing\nReshape and normalize"]
    FeatureProcessing --> NeuralNet["Neural Network\nConv + LSTM + FC layers"]
    NeuralNet --> Prediction["Prediction\nActivity classes"]
```

### Data Organization

The system organizes data into a hierarchical structure:

| Level | Description | Example |
|-------|-------------|---------|
| Session | A continuous recording from one source | One user's workout |
| Chunk | A fixed-size segment from a session | 20 prediction windows |
| Prediction Window | The time unit for making predictions | 100 time steps |
| Sample | Individual sensor readings | Accelerometer X,Y,Z values |

Sources: [src/toolkits/activity_classification/ac_data_iterator.cpp:129-282](), [src/toolkits/activity_classification/ac_data_iterator.hpp:20-243]()

### Data Iterator

The `data_iterator` interface and `simple_data_iterator` implementation handle:

1. Preprocessing raw data to organize it by sessions
2. Chunking sessions into fixed-size windows
3. Providing batches of data for training and inference
4. Managing data augmentation during training

Key parameters:
- `prediction_window`: Number of time steps for each prediction
- `predictions_in_chunk`: Number of prediction windows in each chunk
- `batch_size`: Number of chunks processed in each training step

Sources: [src/toolkits/activity_classification/ac_data_iterator.hpp:24-161](), [src/toolkits/activity_classification/ac_data_iterator.cpp:452-683]()

## Model Architecture

The Activity Classification system uses a neural network architecture combining convolutional and recurrent layers:

```mermaid
flowchart TD
    Input["Input\nShape: (batch, features, 1, prediction_window*predictions_in_chunk)"]
    Reshape["Reshape Layer"]
    Conv1["Conv Layer\n64 filters, 5x1 kernel"]
    Pooling["Max Pooling\n2x1 kernel"]
    LSTM["LSTM Layer\n200 units"]
    FC1["Fully Connected\n128 units"]
    FC2["Output Layer\nnum_classes units"]
    
    Input --> Reshape
    Reshape --> Conv1
    Conv1 --> Pooling
    Pooling --> LSTM
    LSTM --> FC1
    FC1 --> FC2
```

Key architectural parameters:
- `NUM_CONV_FILTERS`: 64 (number of convolutional filters)
- `LSTM_HIDDEN_SIZE`: 200 (size of LSTM hidden state)
- `FULLY_CONNECTED_HIDDEN_SIZE`: 128 (size of fully connected layer)

Sources: [src/toolkits/activity_classification/activity_classifier.cpp:50-54](), [src/toolkits/activity_classification/activity_classifier.cpp:913-990]()

## Training Process

The training process follows these steps:

```mermaid
flowchart TD
    Init["Initialize Model\ninit_model()"]
    PrepData["Prepare Data\ncreate_iterator()"]
    TrainLoop["Training Loop\niterate_training()"]
    Validate["Validation\ncompute_validation_metrics()"]
    Evaluate["Evaluation\nevaluate()"]
    Finalize["Finalize Training\nfinalize_training()"]
    
    Init --> PrepData
    PrepData --> TrainLoop
    TrainLoop --> Validate
    Validate --> TrainLoop
    TrainLoop --> Evaluate
    Evaluate --> Finalize
```

### Training API

The main training method is `train()`, which takes:
- `data`: SFrame containing the time series data
- `target_column_name`: Column containing activity labels
- `session_id_column_name`: Column containing session identifiers
- `validation_data`: Data for validation during training
- `opts`: Training options

Training options include:
- `prediction_window`: Time steps per prediction
- `batch_size`: Number of chunks per training step
- `max_iterations`: Maximum number of training epochs
- `random_seed`: Seed for weight initialization

Sources: [src/toolkits/activity_classification/activity_classifier.cpp:333-362](), [src/toolkits/activity_classification/activity_classifier.hpp:43-45]()

## Inference and Prediction

The Activity Classification system provides multiple methods for inference:

### Prediction Methods

| Method | Description | Return Value |
|--------|-------------|--------------|
| `predict` | Basic prediction method | SArray of class labels or probability vectors |
| `predict_per_window` | Predictions for each window | SFrame with window-level predictions |
| `classify` | Returns both class and probability | SFrame with class labels and probabilities |
| `predict_topk` | Top-k predictions | SFrame with top-k classes and probabilities/ranks |

Sources: [src/toolkits/activity_classification/activity_classifier.cpp:416-701](), [src/toolkits/activity_classification/activity_classifier.hpp:46-54]()

### Inference Pipeline

```mermaid
flowchart LR
    InputData["Input Data\n(SFrame)"] --> CreateIterator["Create Iterator\ncreate_iterator()"]
    CreateIterator --> PerformInference["Perform Inference\nperform_inference()"]
    PerformInference --> ProcessResults["Process Results\nFormat output based on method"]
    ProcessResults --> ReturnOutput["Return Output\n(SArray/SFrame)"]
```

Sources: [src/toolkits/activity_classification/activity_classifier.cpp:416-498]()

## CoreML Export

The Activity Classification system can export trained models to CoreML format for deployment on Apple devices:

```mermaid
flowchart LR
    TuriModel["Activity Classifier\nnn_spec_"] --> ExportMethod["export_to_coreml()\nexport_activity_classifier_model()"]
    ExportMethod --> CoreMLModel["CoreML Model\n.mlmodel file"]
    CoreMLModel --> AppleDevices["iOS/macOS\nApplications"]
```

### Export Process

The `export_to_coreml` method:
1. Converts the model architecture to CoreML format
2. Transfers trained weights to the CoreML model
3. Adds metadata about features, classes, and parameters
4. Saves the model to a file (optional)

Key metadata included in the exported model:
- Feature column names
- Activity class labels
- Prediction window size
- Session identifier column name

Sources: [src/toolkits/activity_classification/activity_classifier.cpp:717-754](), [src/toolkits/activity_classification/activity_classifier.hpp:52-54]()

## Example Usage Flow

The typical workflow for using the Activity Classification system:

1. Prepare time series data in an SFrame with feature columns, session ID, and target labels
2. Split data into training and validation sets
3. Train the model with appropriate hyperparameters
4. Evaluate model performance
5. Use the model for predictions
6. Export to CoreML for mobile deployment

Sources: [src/toolkits/activity_classification/activity_classifier.hpp:66-238]()

---

# Page: Audio Analysis

# Audio Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [userguide/sound_classifier/README.md](userguide/sound_classifier/README.md)
- [userguide/sound_classifier/advanced-usage.md](userguide/sound_classifier/advanced-usage.md)
- [userguide/sound_classifier/export-coreml.md](userguide/sound_classifier/export-coreml.md)
- [userguide/sound_classifier/how-it-works.md](userguide/sound_classifier/how-it-works.md)

</details>



## Purpose and Scope

This document describes the Audio Analysis subsystem in Turi Create, which provides tools for analyzing and classifying audio data. The primary component in this subsystem is the Sound Classifier, which can identify audio clips and categorize them into predefined classes. The Sound Classifier is designed for classifying environmental sounds (like sirens, dog barking, or baby crying) and is not intended for speech recognition. For information about other machine learning toolkits like Computer Vision, see [Computer Vision](#4.1), or for Time Series Analysis, see [Time Series Analysis](#4.2).

Sources: [userguide/sound_classifier/README.md:1-6]()

## System Overview

Audio Analysis in Turi Create processes sound data through a sophisticated pipeline that converts raw audio input into meaningful classifications. The system leverages both signal processing techniques and deep learning to achieve high accuracy across various sound types.

```mermaid
flowchart TD
    subgraph "Audio Analysis System"
        direction LR
        Input["Raw Audio Input (.wav files)"] --> Pipeline["Sound Classification Pipeline"]
        Pipeline --> Output["Classification Results"]
        
        subgraph "Pipeline"
            direction TB
            Stage1["Signal Preprocessing Stage"] --> Stage2["VGGish Feature Extraction Stage"]
            Stage2 --> Stage3["Custom Neural Network Stage"]
        end
        
        Model["tc.sound_classifier.create()"] --> Pipeline
        DeepFeatures["tc.sound_classifier.get_deep_features()"] --> Stage2
    end
```

Sources: [userguide/sound_classifier/how-it-works.md:1-9]()

The Audio Analysis system integrates with the broader Turi Create framework, particularly through its data structures and model export capabilities:

```mermaid
flowchart LR
    subgraph "Turi Create Ecosystem"
        direction TB
        SFrame["SFrame Data Structure"] --> AudioAnalysis["Audio Analysis"]
        AudioAnalysis --> SoundClassifier["Sound Classifier"]
        SoundClassifier --> CoreMLExport["Core ML Export"]
        CoreMLExport --> AppleDevices["iOS/macOS Deployment"]
    end
    
    subgraph "User Workflow"
        direction TB
        LoadAudio["tc.load_audio()"] --> CreateModel["tc.sound_classifier.create()"]
        CreateModel --> Evaluate["model.evaluate()"]
        Evaluate --> ExportModel["model.export_coreml()"]
    end
```

Sources: [userguide/sound_classifier/README.md:1-55](), [userguide/sound_classifier/export-coreml.md:1-14]()

## Sound Classification

The Sound Classifier is the main tool in the Audio Analysis subsystem. It processes audio data through three distinct stages to produce classification results.

### Three-Stage Classification Process

```mermaid
flowchart LR
    subgraph "Sound Classification Pipeline"
        direction TB
        Stage1["1. Signal Preprocessing"] --> Stage2["2. VGGish Feature Extraction"]
        Stage2 --> Stage3["3. Custom Neural Network"]
    end
    
    subgraph "Inputs/Outputs"
        Raw["Raw Audio"] --> Stage1
        Stage3 --> Classes["Class Probabilities"]
    end
    
    subgraph "Implementation"
        AudioPreprocessing["AudioPreprocessing (C++)"] --- Stage1
        VGGishModel["VGGish TensorFlow Model"] --- Stage2
        CustomNN["Custom Dense Layers"] --- Stage3
    end
```

Sources: [userguide/sound_classifier/how-it-works.md:1-9]()

#### 1. Signal Preprocessing Stage

The signal preprocessing stage transforms raw audio data into a format suitable for neural network analysis. This stage involves multiple audio processing techniques:

```mermaid
flowchart LR
    subgraph "Signal Preprocessing Pipeline"
        direction TB
        PCM["PCM Data"] --> Float["Convert to [-1.0, +1.0] Scale"]
        Float --> Mono["Convert to Mono"]
        Mono --> Resample["Resample to 16kHz"]
        Resample --> Windows["Create Overlapping Windows"]
        Windows --> Hamming["Apply Hamming Window"]
        Hamming --> FFT["Fast Fourier Transform"]
        FFT --> Filter["Filter Frequencies"]
        Filter --> MelBank["Apply Mel Filter Banks"]
        MelBank --> Log["Take Natural Logarithm"]
    end
    
    Input["975ms of Audio"] --> PCM
    Log --> Output["96x64 Feature Array"]
```

This stage doesn't learn from the input data; it applies fixed transformations to prepare the audio for feature extraction. The preprocessing pipeline takes 975ms of audio as input and produces a 2D array with dimensions 96x64.

Sources: [userguide/sound_classifier/how-it-works.md:12-32]()

#### 2. VGGish Feature Extraction Stage

The second stage uses Google's VGGish model, a pre-trained convolutional neural network:

```mermaid
flowchart LR
    subgraph "VGGish Feature Extraction"
        direction TB
        Input["96x64 Feature Array"] --> ConvLayers["17-layer CNN (modified VGGish)"]
        ConvLayers --> Output["12,288-dimension Feature Vector"]
    end
```

Key aspects of the VGGish stage:
- Based on Google's pre-trained VGGish network
- Similar architecture to VGG networks used in image classification
- Contains 17 layers of convolution, activation, and pooling
- Modified by removing the last three layers of the original VGGish
- Outputs a 12,288-dimension feature vector
- Remains static during model training (no parameters are updated)
- Eight-bit quantized on non-Linux systems to reduce model size

Sources: [userguide/sound_classifier/how-it-works.md:34-47]()

#### 3. Custom Neural Network Stage

The final stage is a trainable neural network that maps the extracted features to classification outputs:

```mermaid
flowchart LR
    subgraph "Custom Neural Network"
        direction TB
        Input["12,288-dimension Feature Vector"] --> Dense1["Dense Layer (100 units, ReLU)"]
        Dense1 --> Dense2["Dense Layer (100 units, ReLU)"]
        Dense2 --> Softmax["Softmax Layer (n_classes units)"]
        Softmax --> Output["Class Probabilities"]
    end
```

This is the only stage that learns from the training data. By default, it consists of:
- Two dense layers with 100 units each using ReLU activation
- A softmax output layer with one unit per class
- The architecture can be customized through the `custom_layer_sizes` parameter

Sources: [userguide/sound_classifier/how-it-works.md:49-58](), [userguide/sound_classifier/advanced-usage.md:37-43]()

## Usage

### Basic Usage

The Sound Classifier can be used to create models that classify audio into predefined categories. Here's the typical workflow:

1. Load audio data using `tc.load_audio()`
2. Prepare the data with labels and any necessary preprocessing
3. Create the model with `tc.sound_classifier.create()`
4. Evaluate the model and make predictions
5. Save or export the model

Sources: [userguide/sound_classifier/README.md:20-55]()

### Advanced Usage

#### Reusing Deep Features

For iterative model development (like cross-validation or hyperparameter tuning), you can extract deep features once and reuse them:

```mermaid
flowchart LR
    subgraph "Standard Approach"
        direction TB
        AudioData1["Audio Data"] --> Preprocess1["Signal Preprocessing"]
        Preprocess1 --> VGGish1["VGGish Extraction"]
        VGGish1 --> Model1["Custom NN Training"]
    end
    
    subgraph "Optimized Approach"
        direction TB
        AudioData2["Audio Data"] --> DeepFeatures["get_deep_features()"]
        DeepFeatures --> Model2_1["Model 1 Training"]
        DeepFeatures --> Model2_2["Model 2 Training"]
        DeepFeatures --> Model2_N["Model N Training"]
    end
```

By extracting the deep features ahead of time using `tc.sound_classifier.get_deep_features()`, you can skip the computationally expensive preprocessing and VGGish stages when training multiple models, significantly improving performance.

Sources: [userguide/sound_classifier/advanced-usage.md:4-34]()

#### Customizing the Neural Network

The architecture of the custom neural network can be adjusted through the `custom_layer_sizes` parameter:

```mermaid
flowchart TB
    subgraph "Neural Network Customization"
        direction LR
        Default["Default: [100, 100]"] --> Train1["2 Dense Layers (100 units each)"]
        Small["Smaller: [100]"] --> Train2["1 Dense Layer (100 units)"]
        Large["Larger: [1000, 1000]"] --> Train3["2 Dense Layers (1000 units each)"]
        Deep["Deeper: [100, 100, 100]"] --> Train4["3 Dense Layers (100 units each)"]
    end
```

The size and number of layers affect:
- Model accuracy: larger networks may achieve higher accuracy with sufficient data
- Model size: smaller networks produce more compact models
- Training time: larger networks take longer to train

Sources: [userguide/sound_classifier/advanced-usage.md:37-66]()

## Core ML Export and Deployment

Sound Classifier models can be exported to Core ML format for use in iOS and macOS applications:

```mermaid
flowchart TB
    subgraph "Export and Deployment Flow"
        direction TB
        TCModel["Turi Create Sound Classifier"] --> ExportMethod["model.export_coreml()"]
        ExportMethod --> MLModel[".mlmodel File (PipelineClassifier)"]
        MLModel --> XcodeProject["Xcode Project Integration"]
        AuxLibrary["libAudioPreprocessing.dylib"] --> XcodeProject
        XcodeProject --> Deployment["iOS/macOS App"]
    end
```

The exported Core ML model is a `PipelineClassifier` containing models for all three stages of the sound classification process.

### Deployment Requirements

When deploying to iOS/macOS:
- Requires iOS 12+ or macOS 10.14+
- Must include `libAudioPreprocessing.dylib` for the signal preprocessing stage
- For App Store submission, the dylib must be packaged as a Framework
- Input audio must be properly formatted (mono, 16kHz sample rate, specific length)

### Application Integration

To use the model in an application:
1. Process audio in chunks of 15,600 samples (975ms at 16kHz)
2. Convert the audio data to an `MLMultiArray`
3. Feed the array to the model for prediction
4. Aggregate predictions across multiple windows for longer audio files

Sources: [userguide/sound_classifier/export-coreml.md:1-147]()

## Summary

The Audio Analysis subsystem in Turi Create provides a powerful Sound Classification capability through a three-stage pipeline. The system efficiently processes raw audio through signal preprocessing, VGGish feature extraction, and a customizable neural network to classify sounds into predefined categories. The resulting models can be exported to Core ML for deployment on Apple platforms, making it easy to integrate audio classification capabilities into iOS and macOS applications.

---

# Page: Sound Classification

# Sound Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/python/turicreate/test/test_audio_functionality.py](src/python/turicreate/test/test_audio_functionality.py)
- [src/python/turicreate/toolkits/_image_feature_extractor.py](src/python/turicreate/toolkits/_image_feature_extractor.py)
- [src/python/turicreate/toolkits/_tf_utils.py](src/python/turicreate/toolkits/_tf_utils.py)
- [src/python/turicreate/toolkits/activity_classifier/_tf_model_architecture.py](src/python/turicreate/toolkits/activity_classifier/_tf_model_architecture.py)
- [src/python/turicreate/toolkits/drawing_classifier/_tf_drawing_classifier.py](src/python/turicreate/toolkits/drawing_classifier/_tf_drawing_classifier.py)
- [src/python/turicreate/toolkits/object_detector/_tf_image_augmenter.py](src/python/turicreate/toolkits/object_detector/_tf_image_augmenter.py)
- [src/python/turicreate/toolkits/object_detector/_tf_model_architecture.py](src/python/turicreate/toolkits/object_detector/_tf_model_architecture.py)
- [src/python/turicreate/toolkits/sound_classifier/_audio_feature_extractor.py](src/python/turicreate/toolkits/sound_classifier/_audio_feature_extractor.py)
- [src/python/turicreate/toolkits/sound_classifier/_tf_sound_classifier.py](src/python/turicreate/toolkits/sound_classifier/_tf_sound_classifier.py)
- [src/python/turicreate/toolkits/sound_classifier/sound_classifier.py](src/python/turicreate/toolkits/sound_classifier/sound_classifier.py)
- [src/python/turicreate/toolkits/style_transfer/_tf_model_architecture.py](src/python/turicreate/toolkits/style_transfer/_tf_model_architecture.py)
- [userguide/sound_classifier/README.md](userguide/sound_classifier/README.md)
- [userguide/sound_classifier/advanced-usage.md](userguide/sound_classifier/advanced-usage.md)
- [userguide/sound_classifier/export-coreml.md](userguide/sound_classifier/export-coreml.md)
- [userguide/sound_classifier/how-it-works.md](userguide/sound_classifier/how-it-works.md)

</details>



This page documents the Sound Classification toolkit in Turi Create, which enables the creation of machine learning models that can classify audio samples into predefined categories. This toolkit is designed for general sound classification tasks such as identifying environmental sounds (dog barking, car horn, etc.) and is not intended for speech recognition.

For information about other audio analysis capabilities, see [Audio Analysis](#4.3).

## Overview

The Sound Classifier takes audio data as input and outputs classification predictions. The model processes audio through a three-stage pipeline:

1. **Signal preprocessing** - Converts raw audio into a standardized format
2. **Deep feature extraction** - Uses a pre-trained neural network (VGGish) to extract audio features
3. **Custom neural network** - Trains a classifier on these features to predict class labels

This architecture enables high-quality audio classification while allowing for relatively fast training times.

```mermaid
flowchart TD
    subgraph "Sound Classification Pipeline"
        direction LR
        
        A[/"Input Audio Data"/] --> B["Signal Preprocessing"]
        B --> C["VGGish Feature Extraction"]
        C --> D["Custom Neural Network"]
        D --> E[/"Classification Result"/]
    end
    
    classDef inputs fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class A,E inputs;
```

Sources: [src/python/turicreate/toolkits/sound_classifier/sound_classifier.py:234-233](). [userguide/sound_classifier/how-it-works.md:1-58]()

## Creating a Sound Classifier

### Basic Usage

The simplest way to create a sound classifier is to provide an SFrame with audio data and corresponding labels:

```python
import turicreate as tc

# Load audio data
data = tc.load_audio('path/to/audio_files/')

# Create the model
model = tc.sound_classifier.create(data, target='label', feature='audio')

# Make predictions
predictions = model.predict(test_data)
```

The `create` function handles all stages of the pipeline automatically, making it easy to get started.

Sources: [src/python/turicreate/toolkits/sound_classifier/sound_classifier.py:235-479](). [userguide/sound_classifier/README.md:1-55]()

### Input Data Format

The Sound Classifier expects audio data in a specific format:

- Audio data should be provided as an SFrame column of dictionaries
- Each dictionary contains `sample_rate` (integer) and `data` (numpy array) keys
- The `load_audio()` function automatically loads audio files into this format

Example of correctly formatted audio data:
```
{'sample_rate': 16000, 'data': array([-12, 24, 36, ...], dtype=int16)}
```

Sources: [src/python/turicreate/toolkits/sound_classifier/sound_classifier.py:192-199](), [src/python/turicreate/test/test_audio_functionality.py:28-119]()

## Sound Classifier Architecture

The Sound Classifier implements a three-stage pipeline for audio classification:

```mermaid
flowchart LR
    subgraph "Signal Processing Stage"
        direction TB
        SP1["Raw PCM Data"] --> SP2["Normalize to [-1.0, +1.0]"]
        SP2 --> SP3["Convert to Mono"]
        SP3 --> SP4["Resample to 16kHz"]
        SP4 --> SP5["Apply Hamming Window"]
        SP5 --> SP6["Compute Power Spectrum (FFT)"]
        SP6 --> SP7["Apply Mel Filter Banks"]
        SP7 --> SP8["Log Scaling"]
    end
    
    subgraph "VGGish Feature Extraction"
        VGG["Pre-trained CNN\n(modified VGGish)"]
    end
    
    subgraph "Custom Neural Network"
        CL1["Dense Layer (100 units)"] --> CL2["Dense Layer (100 units)"]
        CL2 --> CL3["Softmax Layer"]
    end
    
    SP8 --> VGG
    VGG --> CL1
```

Sources: [src/python/turicreate/toolkits/sound_classifier/_audio_feature_extractor.py:1-196](), [userguide/sound_classifier/how-it-works.md:1-58](), [src/python/turicreate/toolkits/sound_classifier/_tf_sound_classifier.py:1-275]()

### 1. Signal Preprocessing

The first stage transforms raw audio data into a format suitable for neural networks:

- Converts PCM data to floating-point values normalized to [-1.0, +1.0]
- Converts stereo audio to mono by averaging channels
- Resamples audio to 16,000 Hz
- Divides audio into overlapping windows
- Applies a Hamming window function to each segment
- Computes the power spectrum using Fast Fourier Transform
- Applies Mel frequency filter banks
- Takes the natural logarithm of the resulting values

This preprocessing stage produces a 2D array of shape (96, 64) for each 975ms of audio.

Sources: [userguide/sound_classifier/how-it-works.md:12-32](), [src/python/turicreate/toolkits/sound_classifier/_audio_feature_extractor.py:29-72]()

### 2. VGGish Feature Extraction

The second stage uses a pre-trained convolutional neural network called VGGish:

- Developed by Google for audio analysis
- Architecture inspired by VGG image classification networks
- Consists of a series of convolution, activation, and pooling layers
- The original network is modified by removing the last three layers
- Outputs a feature vector of length 12,288 for each preprocessed audio segment
- These features capture high-level audio characteristics

This stage is not trained on the user's data; it uses pre-trained weights.

Sources: [userguide/sound_classifier/how-it-works.md:34-48](), [src/python/turicreate/toolkits/sound_classifier/_audio_feature_extractor.py:73-160]()

### 3. Custom Neural Network

The final stage is a fully-connected neural network that performs the classification:

- By default, consists of two dense layers with 100 units each
- Uses ReLU activation for hidden layers
- Final layer is a softmax layer with one unit per class
- This is the only part of the pipeline that is trained on the user's data
- Layer sizes can be customized via the `custom_layer_sizes` parameter

The output is a probability distribution over the class labels.

Sources: [userguide/sound_classifier/how-it-works.md:49-58](), [src/python/turicreate/toolkits/sound_classifier/_tf_sound_classifier.py:15-115]()

## API Reference

### Creating a Model

The primary function for creating a sound classifier is:

```python
tc.sound_classifier.create(dataset, target, feature='audio', 
                          max_iterations=10, custom_layer_sizes=[100, 100],
                          validation_set='auto', batch_size=64)
```

Key parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `dataset` | SFrame | Input data containing audio and labels |
| `target` | string | Name of column with target labels |
| `feature` | string | Name of column with audio data or deep features |
| `max_iterations` | int | Maximum number of training iterations |
| `custom_layer_sizes` | list | List of integers specifying neural network layer sizes |
| `validation_set` | SFrame/string/None | Validation data, 'auto' to use 5% of training data |
| `batch_size` | int | Training batch size |

Sources: [src/python/turicreate/toolkits/sound_classifier/sound_classifier.py:235-349]()

### Extracting Deep Features

For advanced usage or to improve performance when training multiple models:

```python
tc.sound_classifier.get_deep_features(audio_data, verbose=True)
```

This function performs the first two stages of the pipeline (signal preprocessing and VGGish feature extraction), allowing you to reuse these computationally expensive steps when training multiple models.

Sources: [src/python/turicreate/toolkits/sound_classifier/sound_classifier.py:202-232](), [userguide/sound_classifier/advanced-usage.md:1-66]()

### Model Methods

The `SoundClassifier` class provides the following key methods:

| Method | Description |
|--------|-------------|
| `predict(dataset, output_type='class')` | Predicts class labels or probabilities |
| `classify(dataset)` | Returns predicted class label and probability |
| `evaluate(dataset, metric='auto')` | Evaluates model performance on test data |
| `export_coreml(filename)` | Exports the model for use with Core ML |
| `save(filename)` | Saves the model for later use with Turi Create |

Sources: [src/python/turicreate/toolkits/sound_classifier/sound_classifier.py:625-978]()

## Model Evaluation

The `evaluate` method returns various performance metrics:

```python
metrics = model.evaluate(test_data)
```

The returned metrics include:

| Metric | Description |
|--------|-------------|
| `accuracy` | Overall classification accuracy |
| `auc` | Area under the ROC curve (macro average) |
| `precision` | Precision score (macro average) |
| `recall` | Recall score (macro average) |
| `f1_score` | F1 score (macro average) |
| `log_loss` | Log loss |
| `confusion_matrix` | Confusion matrix as an SFrame |
| `roc_curve` | ROC curve information as an SFrame |

Sources: [src/python/turicreate/toolkits/sound_classifier/sound_classifier.py:673-821](), [src/python/turicreate/test/test_audio_functionality.py:360-375]()

## Integration with TensorFlow

The Sound Classifier uses TensorFlow under the hood for model training and inference:

```mermaid
flowchart TD
    subgraph "Sound Classifier Architecture"
        direction TB
        SC["tc.sound_classifier.create()"] --> SCP["SoundClassifier Class"]
        SCP -- "Feature Extraction" --> AFE["VGGishFeatureExtractor"]
        SCP -- "Model Training/Inference" --> SCTF["SoundClassifierTensorFlowModel"]
    end
    
    subgraph "TensorFlow Backend"
        SCTF --> TF["TensorFlow Graph\nCustom Neural Network"]
        AFE --> VGGTF["VGGish TensorFlow Model"]
    end
    
    subgraph "Core ML Export"
        SCP -- "export_coreml()" --> CMLP["CoreML Pipeline Model"]
        CMLP --> PP["Preprocessing Model"]
        CMLP --> FE["VGGish Feature Extractor"]
        CMLP --> NN["Custom Neural Network"]
    end
```

The implementation uses TensorFlow for:
- Running the VGGish model for feature extraction
- Training the custom neural network
- Making predictions with the trained model

On macOS 10.14+, the VGGish feature extraction uses Core ML instead of TensorFlow for faster performance.

Sources: [src/python/turicreate/toolkits/sound_classifier/_tf_sound_classifier.py:1-275](), [src/python/turicreate/toolkits/sound_classifier/_audio_feature_extractor.py:73-196]()

## Core ML Export

The Sound Classifier can be exported to Core ML format for deployment to iOS or macOS applications:

```python
model.export_coreml('MySoundClassifier.mlmodel')
```

The exported model is a pipeline with three components:
1. A preprocessing model that converts raw audio to the required format
2. The VGGish feature extractor
3. The custom neural network for classification

Requirements for using the exported model:
- iOS 12+ or macOS 10.14+
- Input must be 975ms of audio data at 16kHz sample rate (15,600 samples)
- Audio must be mono (single channel)

You must also include the `libAudioPreprocessing.dylib` file in your application for the preprocessing stage.

Sources: [src/python/turicreate/toolkits/sound_classifier/sound_classifier.py:823-977](), [userguide/sound_classifier/export-coreml.md:1-147]()

## Advanced Usage

### Reusing Deep Features

For tasks like cross-validation or hyperparameter tuning, you can extract deep features once and reuse them:

```python
# Extract deep features once
data['deep_features'] = tc.sound_classifier.get_deep_features(data['audio'])

# Train multiple models using these features
model1 = tc.sound_classifier.create(data, target='label', feature='deep_features')
model2 = tc.sound_classifier.create(data, target='label', feature='deep_features', 
                                  custom_layer_sizes=[200, 200])
```

This approach is significantly faster than repeatedly extracting features for each model.

Sources: [userguide/sound_classifier/advanced-usage.md:1-66](), [src/python/turicreate/test/test_audio_functionality.py:606-670]()

### Customizing the Neural Network

You can customize the architecture of the neural network by adjusting the `custom_layer_sizes` parameter:

```python
# A deeper network with three layers
model = tc.sound_classifier.create(data, target='label', feature='audio',
                                 custom_layer_sizes=[100, 100, 100])

# A wider network
model = tc.sound_classifier.create(data, target='label', feature='audio',
                                 custom_layer_sizes=[500, 500])
```

Larger networks can capture more complex patterns but require more data and training time. They also result in larger exported models.

Sources: [userguide/sound_classifier/advanced-usage.md:37-66](), [src/python/turicreate/toolkits/sound_classifier/sound_classifier.py:271-278]()

## Performance Considerations

- Audio preprocessing and feature extraction are computationally intensive
- Using `get_deep_features()` can save time when training multiple models
- Larger `custom_layer_sizes` increase model capacity but also training time
- On macOS 10.14+, feature extraction uses Core ML for faster performance
- The default batch size is 64, which can be adjusted based on available memory
- Clips shorter than 975ms cannot be classified and will return `None`

Sources: [src/python/turicreate/toolkits/sound_classifier/sound_classifier.py:290-292](), [src/python/turicreate/test/test_audio_functionality.py:504-556]()

## Limitations

- Input audio must be at least 975ms in length for classification
- Not designed for speech recognition tasks
- Exported Core ML models only run on iOS 12+ and macOS 10.14+
- Performance depends on the quality and quantity of training data
- The pre-trained VGGish model cannot be fine-tuned on the user's data

Sources: [userguide/sound_classifier/how-it-works.md:34-48](), [src/python/turicreate/test/test_audio_functionality.py:504-556]()

---

# Page: Model Deployment

# Model Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LinuxGPU.md](LinuxGPU.md)
- [README.md](README.md)
- [src/python/doc/source/turicreate.toolkits.image_analysis.rst](src/python/doc/source/turicreate.toolkits.image_analysis.rst)
- [src/python/turicreate/test/test_activity_classifier.py](src/python/turicreate/test/test_activity_classifier.py)
- [src/python/turicreate/test/test_image_classifier.py](src/python/turicreate/test/test_image_classifier.py)
- [src/python/turicreate/test/test_image_similarity.py](src/python/turicreate/test/test_image_similarity.py)
- [src/python/turicreate/test/test_one_shot_object_detector.py](src/python/turicreate/test/test_one_shot_object_detector.py)
- [src/python/turicreate/toolkits/_data_zoo.py](src/python/turicreate/toolkits/_data_zoo.py)
- [src/python/turicreate/toolkits/_internal_utils.py](src/python/turicreate/toolkits/_internal_utils.py)
- [src/python/turicreate/toolkits/_model.py](src/python/turicreate/toolkits/_model.py)
- [src/python/turicreate/toolkits/_tf_model.py](src/python/turicreate/toolkits/_tf_model.py)
- [src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py](src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py)
- [src/python/turicreate/toolkits/image_analysis/__init__.py](src/python/turicreate/toolkits/image_analysis/__init__.py)
- [src/python/turicreate/toolkits/image_analysis/image_analysis.py](src/python/turicreate/toolkits/image_analysis/image_analysis.py)
- [src/python/turicreate/toolkits/image_classifier/image_classifier.py](src/python/turicreate/toolkits/image_classifier/image_classifier.py)
- [src/python/turicreate/toolkits/image_similarity/image_similarity.py](src/python/turicreate/toolkits/image_similarity/image_similarity.py)
- [src/python/turicreate/toolkits/one_shot_object_detector/one_shot_object_detector.py](src/python/turicreate/toolkits/one_shot_object_detector/one_shot_object_detector.py)
- [src/python/turicreate/toolkits/one_shot_object_detector/util/_augmentation.py](src/python/turicreate/toolkits/one_shot_object_detector/util/_augmentation.py)
- [src/python/turicreate/toolkits/one_shot_object_detector/util/_error_handling.py](src/python/turicreate/toolkits/one_shot_object_detector/util/_error_handling.py)
- [userguide/README.md](userguide/README.md)
- [userguide/SUMMARY.md](userguide/SUMMARY.md)
- [userguide/image_classifier/advanced-usage.md](userguide/image_classifier/advanced-usage.md)
- [userguide/image_classifier/export-coreml.md](userguide/image_classifier/export-coreml.md)
- [userguide/image_similarity/export-coreml.md](userguide/image_similarity/export-coreml.md)
- [userguide/style_transfer/README.md](userguide/style_transfer/README.md)
- [userguide/style_transfer/how-it-works.md](userguide/style_transfer/how-it-works.md)
- [userguide/style_transfer/images/stylized_sframe.png](userguide/style_transfer/images/stylized_sframe.png)

</details>



This page documents the process of deploying trained Turi Create models for use in applications, with a particular focus on exporting models to Core ML format for deployment on Apple platforms (iOS, macOS, watchOS, and tvOS). This section covers the export mechanisms, model-specific configuration options, and basic integration patterns.

For information about creating models, see the individual toolkit documentation sections. For detailed information about Core ML export options for specific model types, see the respective toolkit subsections like [Core ML Export for Image Classifier](#5.1) and [Apple Platform Integration](#5.2).

## Export Process Overview

All models created with Turi Create can be exported to Core ML format through a standardized process. Each model class implements an `export_coreml()` method that handles the conversion to the appropriate Core ML model type.

```mermaid
flowchart LR
    subgraph "Turi Create Model Training"
        RawData["Raw Data"]
        TCModel["Turi Create Model"]
        Training["model = tc.create(...)"]
        RawData --> Training
        Training --> TCModel
    end
    
    subgraph "Model Export"
        ExportMethod["model.export_coreml()"]
        MLModel[".mlmodel File"]
        TCModel --> ExportMethod
        ExportMethod --> MLModel
    end
    
    subgraph "Apple Platform Deployment"
        XcodeProject["Xcode Project"]
        AppCode["Application Code"]
        MLFramework["Core ML/Vision Framework"]
        AppDeployment["iOS/macOS/watchOS/tvOS App"]
        
        MLModel --> XcodeProject
        XcodeProject --> AppCode
        AppCode --> MLFramework
        MLFramework --> AppDeployment
    end
```

Sources: [src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py:255-274](), [src/python/turicreate/toolkits/image_classifier/image_classifier.py:379-392](), [src/python/turicreate/toolkits/one_shot_object_detector/one_shot_object_detector.py:208-255]()

## Supported Model Types

The following Turi Create model types can be exported to Core ML:

| Model Type | Core ML Model Type | Primary Use Case | Export Method |
|------------|-------------------|------------------|---------------|
| Image Classifier | Neural Network Classifier | Classify images into categories | `model.export_coreml(filename)` |
| Image Similarity | Neural Network | Find similar images | `model.export_coreml(filename)` |
| Object Detector | Neural Network | Detect objects in images | `model.export_coreml(filename, include_non_maximum_suppression=True)` |
| One Shot Object Detector | Neural Network | Detect objects with limited examples | `model.export_coreml(filename, include_non_maximum_suppression=True)` |
| Activity Classifier | Neural Network Sequence Classifier | Classify time series data from sensors | `model.export_coreml(filename)` |
| Style Transfer | Neural Network | Apply artistic styles to images | `model.export_coreml(filename)` |
| Drawing Classifier | Neural Network Classifier | Classify hand-drawn sketches | `model.export_coreml(filename)` |
| Sound Classifier | Neural Network Classifier | Classify audio clips | `model.export_coreml(filename)` |

Sources: [README.md:19-38](), [userguide/SUMMARY.md:20-48]()

## Export to Core ML

The export process varies slightly for each model type, but follows a common pattern. Here's the standard export process:

```mermaid
flowchart TD
    subgraph "Core ML Export Process"
        direction LR
        model["Trained Model"]
        export["model.export_coreml(filename)"]
        metadata["Add Metadata"]
        transform["Transform Model Format"]
        mlmodel[".mlmodel File"]
        
        model --> export
        export --> metadata
        metadata --> transform
        transform --> mlmodel
    end
    
    subgraph "Common Metadata Added"
        direction TB
        version["TuriCreate Version"]
        platform["Platform Information"]
        modelType["Model Type"]
        modelParams["Model Parameters"]
        classes["Class Labels (if applicable)"]
        description["Short Description"]
    end
    
    metadata --- Common
    Common --- version
    Common --- platform
    Common --- modelType
    Common --- modelParams
    Common --- classes
    Common --- description
```

Sources: [src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py:255-274](), [src/python/turicreate/toolkits/image_classifier/image_classifier.py:379-392](), [src/python/turicreate/toolkits/_coreml_utils.py]()

### Basic Export Example

To export any trained model to Core ML format, use the `export_coreml()` method:

```python
# Train a model
model = tc.image_classifier.create(data, target='label')

# Export to Core ML
model.export_coreml('MyClassifier.mlmodel')
```

Sources: [userguide/image_classifier/export-coreml.md:1-10](), [README.md:38-60]()

## Model-Specific Export Options

Different model types have specific options available during export to customize the resulting Core ML model.

### Image Classifier Export

Image classifiers are exported as neural networks that transform an input image into a probability distribution over the classes.

```python
# Export an image classifier
model.export_coreml('MyImageClassifier.mlmodel')
```

Sources: [src/python/turicreate/test/test_image_classifier.py:226-243](), [userguide/image_classifier/export-coreml.md:1-33]()

### Object Detector Export

Object detectors can be exported with or without non-maximum suppression, which filters overlapping bounding boxes.

```python
# Export with non-maximum suppression (default)
model.export_coreml('MyObjectDetector.mlmodel', include_non_maximum_suppression=True)

# Export without non-maximum suppression
model.export_coreml('MyObjectDetector.mlmodel', include_non_maximum_suppression=False)
```

Sources: [src/python/turicreate/test/test_one_shot_object_detector.py:208-254]()

### Activity Classifier Export

Activity classifiers are exported as sequence models that can process time series data.

```python
# Export an activity classifier
model.export_coreml('MyActivityClassifier.mlmodel')
```

Sources: [src/python/turicreate/test/test_activity_classifier.py:483-512](), [userguide/activity_classifier/export_coreml.md]()

### Image Similarity Export

Image similarity models are exported as neural networks that extract features from images for comparison.

```python
# Export an image similarity model
model.export_coreml('MyImageSimilarityModel.mlmodel')
```

Sources: [src/python/turicreate/test/test_image_similarity.py:226-270](), [userguide/image_similarity/export-coreml.md:1-31]()

### Style Transfer Export

Style transfer models are exported as neural networks that transform input images according to learned styles.

```python
# Export a style transfer model
model.export_coreml('MyStyleTransfer.mlmodel')
```

Sources: [userguide/style_transfer/README.md:40](), [userguide/style_transfer/export-coreml.md]()

### One-Shot Object Detector Export

One-shot object detectors have similar export options to regular object detectors.

```python
# Export with confidence threshold and IoU threshold options
model.export_coreml('MyOneShotDetector.mlmodel', 
                   include_non_maximum_suppression=True,
                   confidence_threshold=0.25,
                   iou_threshold=0.45)
```

Sources: [src/python/turicreate/toolkits/one_shot_object_detector/one_shot_object_detector.py:208-255]()

## Core ML Model Structure and Metadata

When a model is exported to Core ML format, the export process adds important metadata to help identify and use the model.

```mermaid
classDiagram
    class CoreMLModel {
        +MLModel model
        +user_defined_metadata dict
        +short_description string
        +predict(input) output
    }
    
    class TuriCreateMetadata {
        +version string
        +type string
        +platform string
        +model_type string
        +feature_column string
        +target_column string
        +classes array
        +training_iterations int
        +model_parameters dict
    }
    
    CoreMLModel --> TuriCreateMetadata : contains
```

Sources: [src/python/turicreate/test/test_activity_classifier.py:488-512](), [src/python/turicreate/test/test_image_classifier.py:226-243](), [src/python/turicreate/test/test_one_shot_object_detector.py:208-237]()

Typical metadata fields include:

- `com.github.apple.turicreate.version`: Turi Create version used
- `com.github.apple.os.platform`: Platform information
- `type`: Model type (e.g., "image_classifier", "object_detector")
- `version`: Model version number
- `classes`: List of class labels for classification models
- `feature`: Name of the feature column used during training
- `include_non_maximum_suppression`: For object detection models
- `max_iterations`: Number of training iterations
- `model`: Base model name (e.g., "resnet-50", "VisionFeaturePrint_Scene")

Sources: [src/python/turicreate/test/test_activity_classifier.py:488-512](), [src/python/turicreate/test/test_image_classifier.py:226-243](), [src/python/turicreate/test/test_one_shot_object_detector.py:208-237]()

## Using Exported Models in Apple Applications

Once exported, Core ML models can be integrated into Apple platform applications. The basic integration process involves:

1. Adding the .mlmodel file to your Xcode project
2. Generating the Swift/Objective-C model interface
3. Loading the model and using it for inference

```mermaid
sequenceDiagram
    participant App as "iOS/macOS App"
    participant Vision as "Vision Framework"
    participant CoreML as "Core ML Framework"
    participant Model as "Your .mlmodel"
    
    App->>CoreML: Load model
    CoreML->>Model: Initialize
    Model-->>CoreML: Model instance
    CoreML-->>App: VNCoreMLModel
    
    App->>Vision: Create VNCoreMLRequest with model
    Vision-->>App: VNCoreMLRequest
    
    App->>Vision: Perform request with image
    Vision->>CoreML: Process image
    CoreML->>Model: Forward pass
    Model-->>CoreML: Results
    CoreML-->>Vision: Processed results
    Vision-->>App: VNResults
```

Sources: [userguide/image_classifier/export-coreml.md:10-32](), [userguide/image_similarity/export-coreml.md:10-31]()

### Example Swift Integration (Image Classifier)

```swift
// Load the model
let model = try VNCoreMLModel(for: MyCustomImageClassifier().model)

// Create a Vision request
let request = VNCoreMLRequest(model: model) { [weak self] request, error in
    self?.processClassifications(for: request, error: error)
}
request.imageCropAndScaleOption = .centerCrop

// Process an image
try? VNImageRequestHandler(cgImage: image).perform([request])
```

Sources: [userguide/image_classifier/export-coreml.md:19-26]()

## GPU Acceleration

On supported platforms, exported models can benefit from GPU acceleration:

### macOS GPU Support

On macOS 10.13 or higher, Core ML models will automatically use the GPU when available.

### iOS GPU Support

On iOS devices with Metal-capable GPUs, Core ML models will automatically use the GPU when available.

### Model-Specific GPU Support

Different model types have varying levels of GPU support based on platform:

| Model | macOS 10.13+ | macOS 10.14+ discrete GPUs | macOS 10.15+ integrated GPUs | Linux |
|-------|--------------|----------------------------|------------------------------|-------|
| Image Classification | ✓ | ✓ | ✓ | ✓ |
| Image Similarity | ✓ | ✓ | ✓ | ✓ |
| Object Detection | | ✓ | ✓ | ✓ |
| One Shot Object Detection | | ✓ | ✓ | ✓ |
| Style Transfer | | ✓ | ✓ | ✓ |
| Activity Classification | | ✓ | ✓ | ✓ |
| Drawing Classification | | | | ✓ |
| Sound Classification | ✓ | ✓ | ✓ | ✓ |

Sources: [README.md:125-141](), [LinuxGPU.md:1-26](), [userguide/image_classifier/advanced-usage.md:68-86]()

### Setting Up GPU Support on Linux

For Linux GPU support with NVIDIA GPUs:

1. Install CUDA and cuDNN
2. Add CUDA library path to LD_LIBRARY_PATH
3. Install tensorflow-gpu instead of tensorflow

```bash
export LD_LIBRARY_PATH=/usr/local/cuda/lib64:$LD_LIBRARY_PATH
pip uninstall -y tensorflow
pip install tensorflow-gpu
```

Sources: [LinuxGPU.md:1-26]()

## Custom Model Export Implementation Details

For developers working on extending Turi Create with new model types, the model export process follows a consistent pattern where each model class implements:

1. An `export_coreml` method that handles model-specific export logic
2. Metadata generation for the CoreML model
3. Any model-specific conversion of parameters and weights

The export process is implemented through the underlying C++ extensions, with Python interfaces provided by the model classes.

```mermaid
flowchart LR
    subgraph "Model Class Hierarchy"
        direction TB
        CustomModel["CustomModel Base Class"]
        ModelType1["ImageClassifier"]
        ModelType2["ObjectDetector"]
        ModelType3["ActivityClassifier"]
        ModelType4["OneShotObjectDetector"]
        ModelType5["StyleTransfer"]
        
        CustomModel --> ModelType1
        CustomModel --> ModelType2
        CustomModel --> ModelType3
        CustomModel --> ModelType4
        CustomModel --> ModelType5
    end
    
    subgraph "Export Implementation"
        direction TB
        ExportMethod["export_coreml()"]
        MetadataGen["_get_tc_version_info()"]
        ShortDesc["_mlmodel_short_description()"]
        CoreMLConvert["export_to_coreml()"]
        
        ExportMethod --> MetadataGen
        ExportMethod --> ShortDesc
        ExportMethod --> CoreMLConvert
    end
    
    ModelType1 --- ExportMethod
    ModelType2 --- ExportMethod
    ModelType3 --- ExportMethod
    ModelType4 --- ExportMethod
    ModelType5 --- ExportMethod
```

Sources: [src/python/turicreate/toolkits/_model.py:195-768](), [src/python/turicreate/toolkits/image_classifier/image_classifier.py:379-392](), [src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py:255-274]()

## Summary

Turi Create provides a streamlined workflow for deploying machine learning models to Apple platforms through Core ML export. Each model type implements the `export_coreml()` method with appropriate options for that specific model type. The exported models contain rich metadata and are ready for integration into iOS, macOS, watchOS, and tvOS applications using the Core ML and Vision frameworks.

For platform-specific integration details and example applications, see the [Apple Platform Integration](#5.2) section.

---

# Page: Core ML Export

# Core ML Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ml/neural_net/combine_iterator.hpp](src/ml/neural_net/combine_iterator.hpp)
- [src/ml/neural_net/model_spec.cpp](src/ml/neural_net/model_spec.cpp)
- [src/ml/neural_net/model_spec.hpp](src/ml/neural_net/model_spec.hpp)
- [src/python/turicreate/test/test_drawing_classifier.py](src/python/turicreate/test/test_drawing_classifier.py)
- [src/python/turicreate/test/test_object_detector.py](src/python/turicreate/test/test_object_detector.py)
- [src/python/turicreate/test/test_style_transfer.py](src/python/turicreate/test/test_style_transfer.py)
- [src/python/turicreate/toolkits/drawing_classifier/drawing_classifier.py](src/python/turicreate/toolkits/drawing_classifier/drawing_classifier.py)
- [src/python/turicreate/toolkits/object_detector/object_detector.py](src/python/turicreate/toolkits/object_detector/object_detector.py)
- [src/python/turicreate/toolkits/style_transfer/style_transfer.py](src/python/turicreate/toolkits/style_transfer/style_transfer.py)
- [src/toolkits/coreml_export/neural_net_models_exporter.cpp](src/toolkits/coreml_export/neural_net_models_exporter.cpp)
- [src/toolkits/coreml_export/neural_net_models_exporter.hpp](src/toolkits/coreml_export/neural_net_models_exporter.hpp)
- [src/toolkits/drawing_classifier/dc_data_iterator.cpp](src/toolkits/drawing_classifier/dc_data_iterator.cpp)
- [src/toolkits/drawing_classifier/dc_data_iterator.hpp](src/toolkits/drawing_classifier/dc_data_iterator.hpp)
- [src/toolkits/drawing_classifier/drawing_classifier.cpp](src/toolkits/drawing_classifier/drawing_classifier.cpp)
- [src/toolkits/drawing_classifier/drawing_classifier.hpp](src/toolkits/drawing_classifier/drawing_classifier.hpp)
- [src/toolkits/image_deep_feature_extractor/CMakeLists.txt](src/toolkits/image_deep_feature_extractor/CMakeLists.txt)
- [src/toolkits/image_deep_feature_extractor/class_registrations.cpp](src/toolkits/image_deep_feature_extractor/class_registrations.cpp)
- [src/toolkits/image_deep_feature_extractor/class_registrations.hpp](src/toolkits/image_deep_feature_extractor/class_registrations.hpp)
- [src/toolkits/image_deep_feature_extractor/image_deep_feature_extractor_toolkit.cpp](src/toolkits/image_deep_feature_extractor/image_deep_feature_extractor_toolkit.cpp)
- [src/toolkits/image_deep_feature_extractor/image_deep_feature_extractor_toolkit.hpp](src/toolkits/image_deep_feature_extractor/image_deep_feature_extractor_toolkit.hpp)
- [src/toolkits/image_deep_feature_extractor/image_feature_extractor.hpp](src/toolkits/image_deep_feature_extractor/image_feature_extractor.hpp)
- [src/toolkits/image_deep_feature_extractor/mlmodel_image_feature_extractor.hpp](src/toolkits/image_deep_feature_extractor/mlmodel_image_feature_extractor.hpp)
- [src/toolkits/image_deep_feature_extractor/mlmodel_image_feature_extractor.mm](src/toolkits/image_deep_feature_extractor/mlmodel_image_feature_extractor.mm)
- [src/toolkits/object_detection/object_detector.cpp](src/toolkits/object_detection/object_detector.cpp)
- [src/toolkits/object_detection/object_detector.hpp](src/toolkits/object_detection/object_detector.hpp)
- [src/toolkits/object_detection/od_darknet_yolo_model_trainer.cpp](src/toolkits/object_detection/od_darknet_yolo_model_trainer.cpp)
- [src/toolkits/object_detection/od_darknet_yolo_model_trainer.hpp](src/toolkits/object_detection/od_darknet_yolo_model_trainer.hpp)
- [src/toolkits/object_detection/od_data_iterator.cpp](src/toolkits/object_detection/od_data_iterator.cpp)
- [src/toolkits/object_detection/od_model_trainer.hpp](src/toolkits/object_detection/od_model_trainer.hpp)
- [src/toolkits/object_detection/od_serialization.cpp](src/toolkits/object_detection/od_serialization.cpp)
- [src/toolkits/object_detection/od_serialization.hpp](src/toolkits/object_detection/od_serialization.hpp)
- [src/toolkits/style_transfer/CMakeLists.txt](src/toolkits/style_transfer/CMakeLists.txt)
- [src/toolkits/style_transfer/st_model_trainer.cpp](src/toolkits/style_transfer/st_model_trainer.cpp)
- [src/toolkits/style_transfer/st_model_trainer.hpp](src/toolkits/style_transfer/st_model_trainer.hpp)
- [src/toolkits/style_transfer/st_resnet16_model_trainer.cpp](src/toolkits/style_transfer/st_resnet16_model_trainer.cpp)
- [src/toolkits/style_transfer/st_resnet16_model_trainer.hpp](src/toolkits/style_transfer/st_resnet16_model_trainer.hpp)
- [src/toolkits/style_transfer/style_transfer.cpp](src/toolkits/style_transfer/style_transfer.cpp)
- [src/toolkits/style_transfer/style_transfer.hpp](src/toolkits/style_transfer/style_transfer.hpp)
- [src/toolkits/style_transfer/style_transfer_data_iterator.cpp](src/toolkits/style_transfer/style_transfer_data_iterator.cpp)
- [src/toolkits/style_transfer/style_transfer_data_iterator.hpp](src/toolkits/style_transfer/style_transfer_data_iterator.hpp)
- [test/unity/toolkits/coreml_export/test_neural_nets_model_exporter.cxx](test/unity/toolkits/coreml_export/test_neural_nets_model_exporter.cxx)
- [test/unity/toolkits/drawing_classifier/CMakeLists.txt](test/unity/toolkits/drawing_classifier/CMakeLists.txt)
- [test/unity/toolkits/drawing_classifier/dc_data_utils.hpp](test/unity/toolkits/drawing_classifier/dc_data_utils.hpp)
- [test/unity/toolkits/drawing_classifier/dc_mock_interface.hpp](test/unity/toolkits/drawing_classifier/dc_mock_interface.hpp)
- [test/unity/toolkits/drawing_classifier/test_dc_data_iterator.cxx](test/unity/toolkits/drawing_classifier/test_dc_data_iterator.cxx)
- [test/unity/toolkits/drawing_classifier/test_dc_evaluation.cxx](test/unity/toolkits/drawing_classifier/test_dc_evaluation.cxx)
- [test/unity/toolkits/drawing_classifier/test_dc_prediction.cxx](test/unity/toolkits/drawing_classifier/test_dc_prediction.cxx)
- [test/unity/toolkits/drawing_classifier/test_dc_serialization.cxx](test/unity/toolkits/drawing_classifier/test_dc_serialization.cxx)
- [test/unity/toolkits/drawing_classifier/test_drawing_classifier.cxx](test/unity/toolkits/drawing_classifier/test_drawing_classifier.cxx)
- [test/unity/toolkits/object_detection/test_object_detector.cxx](test/unity/toolkits/object_detection/test_object_detector.cxx)

</details>



This page documents the Core ML export functionality in Turi Create, which allows trained models to be converted to Core ML format (`.mlmodel` files) for deployment on Apple platforms such as iOS, macOS, watchOS, and tvOS.

For information about model deployment on other platforms, see [Model Deployment](#5).

## Overview

Core ML is Apple's framework for integrating machine learning models into apps on Apple devices. Turi Create provides built-in export capabilities that convert trained models to Core ML format, enabling seamless deployment in Apple apps without requiring deep knowledge of machine learning or neural network implementation details.

The Core ML export process handles:
- Converting model parameters and weights to Core ML format
- Adding necessary preprocessing and postprocessing steps
- Setting appropriate input and output specifications
- Including metadata and documentation

Sources: [src/toolkits/coreml_export/neural_net_models_exporter.cpp:14-40](). [src/toolkits/object_detection/object_detector.cpp:710-807](), [src/python/turicreate/toolkits/style_transfer/style_transfer.py:288-366](), [src/python/turicreate/toolkits/drawing_classifier/drawing_classifier.py:256-275]()

## Export Process

### Core ML Export Pipeline

```mermaid
flowchart TD
    subgraph "Turi Create Model"
        TCModel["Trained Model"]
        ExportMethod["export_coreml() Method"]
        ModelProxy["C++ Model Proxy"]
    end
    
    subgraph "Export Process"
        NNExporter["Neural Net Models Exporter"]
        CheckpointExport["Checkpoint.ExportToCoreML()"]
        PipelineSpec["pipeline_spec"]
        ModelWrapper["MLModelWrapper"]
        Metadata["Model Metadata"]
    end
    
    subgraph "Core ML Model"
        MLModel[".mlmodel File"]
        Inputs["Model Inputs"]
        Outputs["Model Outputs"]
        UserDefined["User-defined Metadata"]
    end
    
    TCModel --> ExportMethod
    ExportMethod --> ModelProxy
    ModelProxy --> CheckpointExport
    CheckpointExport --> PipelineSpec
    PipelineSpec --> NNExporter
    NNExporter --> ModelWrapper
    Metadata --> ModelWrapper
    ModelWrapper --> MLModel
    MLModel --> Inputs
    MLModel --> Outputs
    MLModel --> UserDefined
```

Sources: [src/toolkits/object_detection/object_detector.cpp:710-807](), [src/toolkits/coreml_export/neural_net_models_exporter.cpp:139-807]()

### Export Implementation

The export process is implemented differently for each model type but follows a general pattern:

1. The Python `export_coreml()` method calls the corresponding C++ implementation
2. The C++ implementation:
   - Validates export parameters
   - Extracts model weights and architecture from the checkpoint
   - Constructs a Core ML pipeline specification
   - Adds metadata including version, class labels, and user-defined properties
   - Saves the model to the specified path

Each model type has tailored export logic to handle model-specific requirements and optimizations.

Sources: [src/toolkits/object_detection/object_detector.cpp:710-807](), [src/python/turicreate/toolkits/style_transfer/style_transfer.py:288-366](), [src/python/turicreate/toolkits/drawing_classifier/drawing_classifier.py:256-275]()

## Supported Models and Export Options

```mermaid
flowchart LR
    subgraph "Turi Create Models"
        ObjectDetector["Object Detector"]
        StyleTransfer["Style Transfer"]
        DrawingClassifier["Drawing Classifier"]
        ImageClassifier["Image Classifier"]
        ActivityClassifier["Activity Classifier"]
        SoundClassifier["Sound Classifier"]
    end
    
    subgraph "Export Options"
        ODOptions["Object Detector Options:
        - include_non_maximum_suppression
        - iou_threshold
        - confidence_threshold
        - use_nms_layer"]
        
        STOptions["Style Transfer Options:
        - image_shape
        - include_flexible_shape"]
        
        DCOptions["Drawing Classifier:
        - No specific options"]

        ICOptions["Image Classifier:
        - Model-specific options"]

        ACOptions["Activity Classifier:
        - Model-specific options"]

        SCOptions["Sound Classifier:
        - Model-specific options"]
    end
    
    ObjectDetector --> ODOptions
    StyleTransfer --> STOptions
    DrawingClassifier --> DCOptions
    ImageClassifier --> ICOptions
    ActivityClassifier --> ACOptions
    SoundClassifier --> SCOptions
```

Sources: [src/python/turicreate/toolkits/object_detector/object_detector.py:349-426](), [src/python/turicreate/toolkits/style_transfer/style_transfer.py:288-366](), [src/python/turicreate/toolkits/drawing_classifier/drawing_classifier.py:256-275]()

## Model-Specific Export Details

### Object Detector

The Object Detector export process is the most complex of the supported models:

```python
model.export_coreml('ObjectDetector.mlmodel',
                    include_non_maximum_suppression=True,
                    iou_threshold=0.45,
                    confidence_threshold=0.25)
```

| Parameter | Description | Default |
|-----------|-------------|---------|
| `include_non_maximum_suppression` | Whether to include NMS in the model (iOS 12+ only) | `True` |
| `iou_threshold` | Threshold for non-maximum suppression (0-1) | `0.45` |
| `confidence_threshold` | Minimum confidence for predictions (0-1) | `0.25` |
| `use_nms_layer` | Use NMS layer instead of model | `False` |

The exported model takes an image as input and outputs:
- `confidence`: An array of confidence scores for each class and each detected object
- `coordinates`: An array of bounding box coordinates (x, y, width, height)

When `include_non_maximum_suppression` is `True`, the model includes NMS processing to filter overlapping predictions.

Sources: [src/toolkits/object_detection/object_detector.cpp:710-807](), [src/python/turicreate/toolkits/object_detector/object_detector.py:349-426]()

### Style Transfer

```python
model.export_coreml('StyleTransfer.mlmodel',
                    image_shape=(256, 256),
                    include_flexible_shape=True)
```

| Parameter | Description | Default |
|-----------|-------------|---------|
| `image_shape` | Resolution of the input image (height, width) | `(256, 256)` |
| `include_flexible_shape` | Allow variable input image size (min 64x64) | `True` |

The exported model takes two inputs:
- An image to stylize
- A style index (integer) indicating which style to apply

And outputs a stylized image.

Sources: [src/python/turicreate/toolkits/style_transfer/style_transfer.py:288-366]()

### Drawing Classifier

```python
model.export_coreml('DrawingClassifier.mlmodel')
```

The Drawing Classifier has no specific export options beyond the filename. The exported model takes a drawing as input and outputs class probabilities.

Sources: [src/python/turicreate/toolkits/drawing_classifier/drawing_classifier.py:256-275]()

## Technical Implementation

### Core ML Model Representation

```mermaid
flowchart TD
    subgraph "Exported CoreML Model Structure"
        MLModel["MLModel"]
        ModelDesc["ModelDescription"]
        
        subgraph "Neural Network"
            Pipeline["Pipeline"]
            Preprocessing["Image Preprocessing"]
            NN["Neural Network"]
            PostProcessing["Optional Post-Processing"]
        end
        
        subgraph "Metadata"
            UserDefined["User-Defined Metadata"]
            InputDesc["Input Description"]
            OutputDesc["Output Description"]
            Version["TC Version Info"]
        end
    end
    
    MLModel --> ModelDesc
    MLModel --> Pipeline
    Pipeline --> Preprocessing
    Pipeline --> NN
    Pipeline --> PostProcessing
    ModelDesc --> InputDesc
    ModelDesc --> OutputDesc
    MLModel --> UserDefined
    UserDefined --> Version
```

Sources: [src/toolkits/coreml_export/neural_net_models_exporter.cpp:139-807](), [src/toolkits/object_detection/object_detector.cpp:765-790]()

### Core Model Export Components

The Core ML export functionality is built on several key components:

1. **Model Checkpoint**: Contains the trained model weights and architecture
   - `Checkpoint.ExportToCoreML()`: Exports the model's neural network to Core ML format

2. **Neural Net Models Exporter**: Utility functions in `neural_net_models_exporter.cpp`
   - `export_object_detector_model()`: Creates Core ML models for object detection
   - Functions for setting up model inputs, outputs, and preprocessing

3. **MLModelWrapper**: C++ wrapper for Core ML models
   - Handles adding metadata and saving the model to disk
   - Encapsulates the Core ML protobuf model specification

4. **Model Conversion Logic**:
   - Handles conversions between Turi Create's internal format and Core ML's format
   - Sets up the appropriate inputs, outputs, and preprocessing steps for each model type

Sources: [src/toolkits/coreml_export/neural_net_models_exporter.cpp:94-807](), [src/toolkits/coreml_export/neural_net_models_exporter.hpp:20-39]()

## Additional Information

### Metadata and Documentation

All exported models include metadata to document:
- The version of Turi Create used
- Model type and parameters
- Input and output specifications
- Class labels (for classification models)
- Custom user-defined metadata

This metadata helps developers understand the model's capabilities and requirements.

Sources: [src/toolkits/object_detection/object_detector.cpp:764-789](), [src/python/turicreate/toolkits/object_detector/object_detector.py:415-426]()

### Model Quantization and Optimization

For neural network-based models, the export process may include optimization steps:
- Quantization (for reducing model size)
- Layer fusion (for performance)
- Specific optimizations for Apple's Neural Engine

These optimizations are handled automatically during the export process to ensure optimal performance on target devices.

Sources: [src/ml/neural_net/model_spec.cpp:100-114]()

### Best Practices

When exporting models to Core ML:

1. **Version Control**: Core ML model format has evolved across iOS versions. Models with advanced features may not work on older iOS versions.
   
2. **Model Size**: Consider the size of your exported model. Larger models take more disk space and may load more slowly.
   
3. **Input Processing**: Ensure input images are properly prepared before passing to the model (resizing, normalization, etc.).
   
4. **Testing**: Test the exported model thoroughly on the target iOS/macOS version to verify correct behavior.

5. **Documentation**: Use the generated model metadata to understand input requirements and output format.

Sources: [src/python/turicreate/toolkits/object_detector/object_detector.py:349-426]()

---

# Page: Apple Platform Integration

# Apple Platform Integration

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
- [userguide/sound_classifier/README.md](userguide/sound_classifier/README.md)
- [userguide/sound_classifier/advanced-usage.md](userguide/sound_classifier/advanced-usage.md)
- [userguide/sound_classifier/export-coreml.md](userguide/sound_classifier/export-coreml.md)
- [userguide/sound_classifier/how-it-works.md](userguide/sound_classifier/how-it-works.md)
- [userguide/style_transfer/README.md](userguide/style_transfer/README.md)
- [userguide/style_transfer/how-it-works.md](userguide/style_transfer/how-it-works.md)
- [userguide/style_transfer/images/stylized_sframe.png](userguide/style_transfer/images/stylized_sframe.png)

</details>



This page provides a comprehensive guide on how to integrate Turi Create machine learning models into Apple platforms (iOS, macOS, watchOS, and tvOS) using Core ML. It covers the export process, integration patterns, and platform-specific considerations. For information about the export process itself, see [Core ML Export](#5.1).

## Overview of Turi Create to Core ML Workflow

Turi Create provides a seamless workflow for creating machine learning models that can be used in Apple applications through Core ML. The general process consists of three main stages:

1. Training a model in Turi Create
2. Exporting the model to Core ML format
3. Integrating the Core ML model into an Apple platform application

This integration allows developers to leverage sophisticated machine learning capabilities without having to implement complex algorithms in their applications.

```mermaid
flowchart LR
    subgraph "Turi Create Environment"
        trainData["Training Data"]
        modelCreation["Model Creation"]
        modelTraining["Model Training"]
        coreMLExport["Core ML Export"]
    end

    subgraph "Apple Platform Development"
        xcode["Xcode Integration"]
        frameworks["Apple Frameworks\n(Core ML, Vision, etc.)"]
        deployment["iOS/macOS/watchOS/tvOS\nApplication"]
    end

    trainData --> modelCreation
    modelCreation --> modelTraining
    modelTraining --> coreMLExport
    coreMLExport --> xcode
    xcode --> frameworks
    frameworks --> deployment
```

Sources: 
- README.md
- userguide/README.md
- userguide/style_transfer/README.md

## Core ML Model Integration Process

The integration of Turi Create models into Apple platform applications follows a common pattern across different model types, but with some model-specific variations.

```mermaid
flowchart TD
    subgraph "Turi Create"
        modelTraining["Model Training in Turi Create"]
        exportAPI["export_coreml() API"]
        mlModel[".mlmodel File"]
    end

    subgraph "Xcode Development"
        dragDrop["Drag & Drop\n.mlmodel into Xcode"]
        codeGen["Swift/Objective-C\nCode Generation"]
        modelCompile["Core ML Model Compilation"]
    end

    subgraph "Application Integration"
        visionIntegration["Vision Framework Integration\n(for image models)"]
        coreMlIntegration["Direct Core ML Usage"]
        modelInference["Model Inference"]
        userInterface["User Interface"]
    end

    modelTraining --> exportAPI
    exportAPI --> mlModel
    mlModel --> dragDrop
    dragDrop --> codeGen
    dragDrop --> modelCompile
    modelCompile --> coreMlIntegration
    modelCompile --> visionIntegration
    coreMlIntegration --> modelInference
    visionIntegration --> modelInference
    modelInference --> userInterface
```

Sources:
- userguide/image_classifier/export-coreml.md
- userguide/sound_classifier/export-coreml.md
- userguide/image_similarity/export-coreml.md

## Integration with Apple Frameworks

Turi Create models exported to Core ML can be integrated with various Apple frameworks to provide enhanced functionality and performance. The choice of framework depends on the model type and application requirements.

### Vision Framework Integration

Image-based models (image classification, object detection, style transfer, etc.) can be integrated with the Vision framework, which provides high-level APIs for processing images and video.

```swift
let model = try VNCoreMLModel(for: MyCustomImageClassifier().model)

let request = VNCoreMLRequest(model: model, completionHandler: { [weak self] request, error in
    self?.processClassifications(for: request, error: error)
})
request.imageCropAndScaleOption = .centerCrop
```

### Direct Core ML Integration

For models that don't require Vision framework, you can use Core ML directly:

```swift
let model = MyModelName()
let prediction = try? model.prediction(input: modelInput)
```

Sources:
- userguide/image_classifier/export-coreml.md
- userguide/image_similarity/export-coreml.md

## Model-Specific Integration Guidelines

Different types of Turi Create models require specific integration approaches when used in Apple platform applications.

### Image-Based Models

Models such as Image Classifier, Object Detector, Style Transfer, and Image Similarity typically use the Vision framework for seamless integration with image and video processing workflows.

```mermaid
flowchart LR
    subgraph "Image Acquisition"
        camera["Camera Input"]
        photoLibrary["Photo Library"]
        staticImage["Static Image"]
    end

    subgraph "Core ML Processing"
        visionFramework["Vision Framework"]
        coreMLModel["Core ML Model\n(.mlmodel)"]
        predictionResults["Prediction Results"]
    end

    subgraph "Application Logic"
        resultProcessing["Result Processing"]
        userInterface["User Interface Update"]
    end

    camera --> visionFramework
    photoLibrary --> visionFramework
    staticImage --> visionFramework
    visionFramework --> coreMLModel
    coreMLModel --> predictionResults
    predictionResults --> resultProcessing
    resultProcessing --> userInterface
```

Sources:
- userguide/image_classifier/export-coreml.md
- userguide/image_similarity/export-coreml.md
- userguide/style_transfer/README.md

### Sound Classifier Integration

Sound Classifier models require additional components for audio preprocessing:

1. The exported model will be a `PipelineClassifier` containing models for signal preprocessing, feature extraction, and classification
2. The model requires `libAudioPreprocessing.dylib` to function properly
3. Audio data must be properly formatted (mono, 16kHz sample rate)

```mermaid
flowchart TD
    subgraph "Required Components"
        mlmodel[".mlmodel File"]
        dylib["libAudioPreprocessing.dylib"]
    end

    subgraph "Application Integration"
        xcodeAdd["Add Components to Xcode Project"]
        bundleRes["Add dylib to Bundle Resources"]
        embedBin["Add dylib to Embedded Binaries"]
        linkFrameworks["Link Frameworks"]
    end

    subgraph "Audio Processing"
        audioInput["Audio Input (16kHz, mono)"]
        audioChunking["Audio Chunking (15,600 samples)"]
        modelPrediction["Model Prediction"]
        resultAggregation["Result Aggregation"]
    end

    mlmodel --> xcodeAdd
    dylib --> xcodeAdd
    xcodeAdd --> bundleRes
    xcodeAdd --> embedBin
    xcodeAdd --> linkFrameworks
    
    audioInput --> audioChunking
    audioChunking --> modelPrediction
    modelPrediction --> resultAggregation
```

**Special Note**: For App Store submission, the `libAudioPreprocessing.dylib` must be packaged into a Framework to avoid iTunes Connect errors.

Sources:
- userguide/sound_classifier/export-coreml.md

### Activity Classifier Integration

Activity Classifier models process sensor data for applications like fitness tracking or gesture recognition:

1. Input data should be formatted as sliding windows of sensor readings
2. Predictions can be made continuously as new sensor data arrives
3. On devices with neural engines, inference can be accelerated significantly

Sources:
- userguide/activity_classifier/export_coreml.md

## Performance Optimization

### GPU Acceleration

On compatible devices, Core ML can leverage GPU acceleration for improved performance:

- iOS 12+ and macOS 10.14+ for many model types
- Neural Engine acceleration on devices with A12 Bionic chips or newer
- For optimal performance in macOS, use devices with discrete GPUs or macOS 10.15+ with integrated GPUs

Sources:
- README.md
- LinuxGPU.md

### Model Size Considerations

To optimize Core ML models for Apple platforms:

1. Consider using smaller network architectures when creating models in Turi Create
2. For image classifiers, consider using `squeezenet_v1.1` which trades some accuracy for smaller model size
3. Use appropriate input sizes - larger inputs may improve accuracy but increase model size and inference time

Sources:
- userguide/image_classifier/advanced-usage.md

## Integration Examples for Specific Models

### Image Classifier Integration

```swift
// Create a model instance
let model = try VNCoreMLModel(for: MyCustomImageClassifier().model)

// Create a Vision request
let request = VNCoreMLRequest(model: model, completionHandler: { [weak self] request, error in
    self?.processClassifications(for: request, error: error)
})
request.imageCropAndScaleOption = .centerCrop

// Process an image
try? VNImageRequestHandler(cgImage: image.cgImage!).perform([request])
```

Sources:
- userguide/image_classifier/export-coreml.md

### Sound Classifier Integration

Sound classification requires proper formatting of audio data and aggregation of results from multiple prediction windows:

```swift
// Read audio data
let buffer = AVAudioPCMBuffer(pcmFormat: audioFormat, frameCapacity: frameCount)

// Process audio in chunks of 15,600 samples (975ms at 16kHz)
let windowSize = 15600
let audioData = try MLMultiArray(shape:[windowSize as NSNumber], dataType:.float32)

// Make predictions on audio chunks
let modelInput = my_sound_classifierInput(audio: audioData)
let modelOutput = try model.prediction(input: modelInput)
results.append(modelOutput.categoryProbability)

// Aggregate results across windows
var probSums = Dictionary<String, Double>()
for r in results {
    for (label, prob) in r {
        probSums[label] = (probSums[label] ?? 0) + prob
    }
}
```

Sources:
- userguide/sound_classifier/export-coreml.md

### Style Transfer Integration

Style transfer models can be applied to images to create artistic effects:

```swift
// Create the model
let model = try MLModel(contentsOf: modelURL)

// Prepare input image
let imageConstraint = model.modelDescription.inputDescriptionsByName["image"]!.imageConstraint!
let inputImage = imagePreprocessing(originalImage, imageConstraint)

// Create input object
let input = try MLDictionaryFeatureProvider(dictionary: ["image": inputImage])

// Get prediction
let outputFeatures = try model.prediction(from: input)
let stylizedImage = outputFeatures.featureValue(for: "stylizedImage")!.imageBufferValue!
```

Sources:
- userguide/style_transfer/README.md

## Troubleshooting Common Issues

### Model Compatibility

- Ensure you're using the correct version of Xcode and Core ML for your exported models
- Models created with newer versions of Turi Create may require recent versions of iOS/macOS
- Special models like Sound Classifier require iOS 12+ and macOS 10.14+

### Performance Issues

- Use appropriate input sizes for your models - larger inputs increase processing time
- For image processing, consider using `.centerCrop` or `.scaleFill` options in VNCoreMLRequest
- Monitor memory usage especially when processing media files

### Common Error Cases

- Missing dependencies (e.g., `libAudioPreprocessing.dylib` for Sound Classifier)
- Incorrect input formats (dimensions, channels, etc.)
- Submission rejections due to improperly packaged dynamic libraries

Sources:
- userguide/sound_classifier/export-coreml.md

## Summary

Integrating Turi Create models with Apple platforms provides a powerful way to include machine learning capabilities in your applications. By following the guidelines in this document, you can:

1. Export your Turi Create models to Core ML format
2. Integrate them appropriately based on model type
3. Optimize performance for different Apple devices
4. Handle platform-specific requirements and considerations

The integration process varies slightly depending on the model type, but follows a common pattern that leverages Apple's ML frameworks to provide seamless user experiences.

Sources:
- README.md
- userguide/SUMMARY.md