# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [conversion/test_luatorch.lua](conversion/test_luatorch.lua)
- [docs/faq.md](docs/faq.md)
- [docs/index.md](docs/index.md)
- [docs/release-notes.md](docs/release-notes.md)
- [images/performance.png](images/performance.png)
- [openface/__init__.py](openface/__init__.py)
- [openface/openfacenet.py](openface/openfacenet.py)
- [requirements.txt](requirements.txt)

</details>



OpenFace is a free and open-source face recognition system that uses deep neural networks to generate face embeddings for recognition tasks. This document provides a comprehensive introduction to the OpenFace system, its architecture, core components, and capabilities.

The system implements the face recognition approach described in the CVPR 2015 paper "FaceNet: A Unified Embedding for Face Recognition and Clustering" by Schroff et al. at Google, generating 128-dimensional face embeddings that can be used for multiple face analysis tasks.

Sources: [README.md:1-4](), [docs/index.md:24-28]()

## System Purpose and Capabilities

OpenFace addresses the challenge of face recognition by providing a complete pipeline from raw images to face recognition results. The system:

1. Detects faces in images using pre-trained models
2. Aligns detected faces to standardize their orientation and position
3. Generates compact, discriminative 128-dimensional embeddings for each face
4. Provides utilities for comparing faces or classifying identities using these embeddings

Unlike traditional face recognition systems, OpenFace's embeddings have the mathematical property that distance between embeddings directly correlates to face similarity, making it effective for clustering, verification, and classification tasks.

Sources: [docs/index.md:78-107](), [README.md:40-53]()

## Core Architecture

The OpenFace system consists of several interconnected components organized into a pipeline architecture:

```mermaid
flowchart TD
    subgraph "Input Processing"
        A["Input Image"] --> B["Face Detection"]
        B --> C["Face Alignment"]
    end
    
    subgraph "Feature Extraction"
        C --> D["Neural Network Processing"]
        D --> E["Face Embedding Vector"]
    end
    
    subgraph "Applications"
        E --> F1["Face Comparison"]
        E --> F2["Face Classification"]
        E --> F3["Face Clustering"]
    end
    
    subgraph "Code Components"
        B <--> G["AlignDlib"]
        D <--> H["TorchNeuralNet/OpenFaceNet"]
        F2 <--> I["SVM/Classifier"]
    end
```

The diagram above shows the fundamental pipeline that transforms an input image into actionable face recognition results. The system uses dlib for face detection and alignment, and custom neural networks implemented in PyTorch/Torch for generating face embeddings.

Sources: [openface/__init__.py:1-10](), [README.md:40-53]()

## System Components and Organization

OpenFace is organized into several key directories, each serving specific functions within the system:

```mermaid
graph LR
    subgraph "Core Library"
        A["openface/"] --> B["AlignDlib"]
        A --> C["TorchNeuralNet"]
        A --> D["OpenFaceNet"]
        A --> E["Data Processing"]
    end
    
    subgraph "Training System"
        F["training/"] --> G["train.lua"]
        F --> H["dataset.lua"]
    end
    
    subgraph "Applications"
        K["demos/"] --> L["classifier.py"]
        K --> M["compare.py"]
        K --> N["web demo"]
        K --> O["batch-represent"]
    end
    
    subgraph "Evaluation"
        P["evaluation/"] --> Q["lfw.py"]
    end
    
    B --> L
    B --> M
    C --> L
    C --> M
    C --> O
```

The core library provides face alignment and neural network functionality, which applications build upon for specific use cases. The training system offers tools for training neural networks, while the evaluation system measures their performance.

Sources: [README.md:40-53](), [openface/__init__.py:1-10]()

## Face Recognition Pipeline

The complete face recognition pipeline in OpenFace follows these steps:

1. **Face Detection**: Input images are processed to detect face regions using dlib's pre-trained face detector.

2. **Face Alignment**: Detected faces are aligned to a standard position using facial landmarks, ensuring that key features (especially eyes and lips) appear in consistent locations.

3. **Feature Extraction**: The aligned face image is passed through a deep neural network to generate a 128-dimensional embedding vector that represents the face's unique characteristics.

4. **Application**: The embedding vectors can be used for:
   - Face verification (comparing two faces)
   - Face identification (classifying a face among known identities)
   - Face clustering (grouping similar faces)

This table summarizes the pipeline steps and the corresponding components:

| Pipeline Stage | Responsible Component | Input | Output |
|----------------|------------------------|-------|--------|
| Face Detection | AlignDlib | Raw image | Detected face rectangles |
| Face Alignment | AlignDlib | Face rectangles | Aligned face images (96x96) |
| Feature Extraction | TorchNeuralNet/OpenFaceNet | Aligned face images | 128D embedding vectors |
| Comparison | Euclidean distance calculation | Pairs of embeddings | Similarity score |
| Classification | SVM or other classifiers | Embedding + training data | Identity prediction |

Sources: [docs/index.md:78-107](), [README.md:40-53]()

## Neural Network Architecture

OpenFace uses a deep convolutional neural network architecture based on the FaceNet model to generate face embeddings:

```mermaid
flowchart TD
    A["Input (96x96 RGB Image)"] --> B["Convolutional Layers"]
    B --> C["Inception Modules"]
    C --> D["Pooling Layers"]
    D --> E["Linear Layer"]
    E --> F["L2 Normalization"]
    F --> G["128D Unit Hypersphere Embedding"]
```

The neural network architecture is implemented in the `OpenFaceNet` class, which includes:
- Initial convolutional layers for feature extraction
- Multiple inception modules for complex pattern recognition
- A final linear layer to produce the 128-dimensional embedding
- L2 normalization to ensure embeddings lie on a unit hypersphere

The model is trained using triplet loss to minimize the distance between embeddings of the same identity while maximizing distance between different identities.

Sources: [openface/openfacenet.py:98-175]()

## Key Classes and Components

### AlignDlib

The `AlignDlib` class handles face detection and alignment using dlib's pre-trained models:

```mermaid
classDiagram
    class AlignDlib {
        +detectFace(img)
        +findLandmarks(img, bbox)
        +align(img, imgDim, bbox)
    }
```

### TorchNeuralNet / OpenFaceNet

The `TorchNeuralNet` and `OpenFaceNet` classes encapsulate the neural network models that generate face embeddings:

```mermaid
classDiagram
    class TorchNeuralNet {
        +forward(img)
    }
    
    class OpenFaceNet {
        +forward(img)
    }
    
    TorchNeuralNet --|> "uses" OpenFaceNet
```

The `OpenFaceNet` class implements the complex neural network architecture including Inception modules and produces the final 128-dimensional embeddings.

Sources: [openface/__init__.py:1-10](), [openface/openfacenet.py:98-175]()

## Deployment and Usage Options

OpenFace can be deployed in several ways:

1. **Python Package**: Install the required dependencies and use the OpenFace API directly
2. **Docker Container**: Use pre-built Docker images for a consistent environment
3. **Web Service**: Deploy the web demo for interactive use

The system requires several dependencies, including:
- numpy, scipy, pandas, scikit-learn for data processing
- opencv-python for image processing
- dlib for face detection and alignment
- torch and torchvision for neural network operations

Sources: [requirements.txt:1-9]()

## Performance Considerations

OpenFace's performance depends on several factors:

- **Face detection** is typically the most time-consuming part of the pipeline
- **Neural network inference** time depends on whether GPU acceleration is available
- **Image size** significantly impacts processing time

Optimization strategies include:
- Resizing input images to reduce face detection time
- Compiling dlib with AVX instructions
- Using OpenBLAS for faster matrix operations

Sources: [docs/faq.md:12-33](), [docs/faq.md:34-47]()

## Applications

OpenFace includes several demo applications that showcase its capabilities:

1. **Face Comparison** (demos/compare.py): Compare two faces and calculate similarity
2. **Face Classification** (demos/classifier.py): Train and use classifiers for identity recognition
3. **Web Demo** (demos/web): Real-time web-based face recognition
4. **Batch Processing** (batch-represent): Generate embeddings for large sets of images

Sources: [README.md:40-53]()

## Version History

OpenFace has evolved through several versions, with significant improvements in accuracy and performance:

- **Version 0.2.0** (2016/01/19): Major training improvements increasing accuracy from 76.1% to 92.9%
- **Version 0.2.1** (2016/01/25): Bug fixes and improved error messages

Sources: [docs/release-notes.md:1-28]()

## Related Resources

For more detailed information about specific aspects of OpenFace, refer to:

- For installation instructions, see [Installation and Setup](#2)
- For details on the core components, see [Core Components](#3)
- For information about training new models, see [Training](#5)
- For deployment options, see [Development and Testing](#6)

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [conversion/test_luatorch.lua](conversion/test_luatorch.lua)
- [docs/index.md](docs/index.md)
- [docs/release-notes.md](docs/release-notes.md)
- [openface/__init__.py](openface/__init__.py)
- [openface/align_dlib.py](openface/align_dlib.py)
- [openface/data.py](openface/data.py)
- [openface/helper.py](openface/helper.py)
- [openface/openfacenet.py](openface/openfacenet.py)
- [openface/torch_neural_net.lutorpy.py](openface/torch_neural_net.lutorpy.py)
- [openface/torch_neural_net.py](openface/torch_neural_net.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page describes the high-level architecture of OpenFace, detailing the core components and how they interact to perform face recognition tasks. The document covers the system's pipeline from image input to face embedding output and explains the key modules that enable face recognition functionality.

For information on installation and configuration, see [Installation and Setup](#2). For details about specific neural network models, see [Neural Network and Face Embeddings](#3.2).

## Overview

OpenFace is a face recognition system that uses deep neural networks to generate face embeddings for recognition tasks. The system follows a pipeline approach, processing images through several stages to produce face representations that can be used for identification, verification, or clustering.

```mermaid
flowchart TD
    A["Input Image"] --> B["Face Detection"]
    B --> C["Face Alignment"]
    C --> D["Neural Network Feature Extraction"]
    D --> E["Face Embedding Vector (128-dimensional)"]
    
    E --> F1["Face Comparison"]
    E --> F2["Face Classification"]
    
    classDef primary fill:#ddd,stroke:#333,stroke-width:2px
    class D,E primary
```

Sources: [openface/align_dlib.py:63-201](), [openface/torch_neural_net.py:34-206](), [openface/openfacenet.py:98-175](), [README.md:40-53]()

## Core Components

OpenFace consists of several key modules that work together to implement the face recognition pipeline:

```mermaid
graph TD
    subgraph "Core Library Components"
        A["AlignDlib"] --> |"Face Detection\n& Alignment"| B["Aligned Face Image"]
        B --> C["TorchNeuralNet / OpenFaceNet"]
        C --> |"Feature Extraction"| D["Face Embedding (128-d vector)"]
    end
    
    subgraph "Support Components"
        E["Image Data Module"]
        F["Helper Functions"]
    end
    
    subgraph "Applications"
        G["compare.py"]
        H["classifier.py"]
        I["Web Demo"]
        J["batch-represent"]
    end
    
    D --> G
    D --> H
    D --> I
    D --> J
    E --> A
```

Sources: [openface/__init__.py:3-10](), [README.md:40-53]()

The system consists of three main components:

1. **Face Detection and Alignment** (`AlignDlib`): Locates faces in images and normalizes them to a standard pose
2. **Neural Network Feature Extraction** (`TorchNeuralNet`/`OpenFaceNet`): Processes aligned face images to extract face embeddings
3. **Applications**: Various tools that use face embeddings for comparison, classification, or visualization

These components are implemented as Python classes that can be imported and used in applications.

## Face Detection and Alignment System

The face detection and alignment component is implemented by the `AlignDlib` class:

```mermaid
classDiagram
    class AlignDlib {
        +INNER_EYES_AND_BOTTOM_LIP: list
        +OUTER_EYES_AND_NOSE: list
        +__init__(facePredictor, faceDetector, upsample)
        +getAllFaceBoundingBoxes(rgbImg): rectangles
        +getLargestFaceBoundingBox(rgbImg, skipMulti): rectangle
        +findLandmarks(rgbImg, bb): list
        +align(imgDim, rgbImg, bb, landmarks, landmarkIndices, skipMulti): numpy.ndarray
    }
```

Sources: [openface/align_dlib.py:63-201]()

The alignment process works as follows:

1. Detect face bounding boxes in an image using dlib's face detector
2. Find facial landmarks (eyes, nose, lips) within each bounding box
3. Apply an affine transformation to normalize face position and orientation
4. Output a standardized face image for further processing

This component leverages the dlib library for face detection and facial landmark estimation, and OpenCV for image transformation operations.

## Neural Network System

OpenFace provides two implementations for neural network processing:

### 1. Torch Implementation (via Python Interface)

```mermaid
classDiagram
    class TorchNeuralNet {
        +defaultModel: string
        +__init__(model, imgDim, cuda)
        +__enter__()
        +__exit__(exc_type, exc_value, traceback)
        +forwardPath(imgPath): numpy.ndarray
        +forward(rgbImg): numpy.ndarray
    }
```

Sources: [openface/torch_neural_net.py:34-206]()

The `TorchNeuralNet` class:
- Creates a Lua subprocess running Torch
- Communicates with the subprocess to process images
- Returns face embeddings as 128-dimensional vectors

### 2. PyTorch Implementation

```mermaid
classDiagram
    class OpenFaceNet {
        +__init__()
        +forward(x): Tensor
    }
    
    class Inception {
        +__init__(inputSize, reduceSize, outputSize, kernelSize, kernelStride, reduceStride, pool, activation, batchNorm, padding)
        +forward(x): Tensor
    }
    
    OpenFaceNet --> Inception
```

Sources: [openface/openfacenet.py:23-175]()

The `OpenFaceNet` class:
- Implements the neural network directly in PyTorch
- Uses Inception modules for feature extraction
- Outputs normalized 128-dimensional face embeddings

## Data Flow Pipeline

The complete data flow through the OpenFace system is as follows:

```mermaid
sequenceDiagram
    participant User
    participant Image as Image Data
    participant AlignDlib
    participant NeuralNet as TorchNeuralNet/OpenFaceNet
    participant Application as Applications
    
    User->>Image: Input image
    Image->>AlignDlib: RGB image data
    AlignDlib->>AlignDlib: Detect face
    AlignDlib->>AlignDlib: Find landmarks
    AlignDlib->>AlignDlib: Apply transformation
    AlignDlib->>NeuralNet: Aligned face (96x96)
    NeuralNet->>NeuralNet: Forward pass through network
    NeuralNet->>Application: 128D face embedding
    Application->>User: Recognition result
```

Sources: [openface/align_dlib.py:158-201](), [openface/torch_neural_net.py:189-206](), [docs/index.md:79-108]()

## Face Embedding Properties

The 128-dimensional face embeddings produced by OpenFace have important mathematical properties:

1. **Unit vectors**: All embeddings are normalized to have unit length (L2-norm = 1)
2. **Euclidean distance**: Distances between embeddings represent face similarity
3. **Triplet property**: Embeddings are trained so that the same person's faces are closer together than different people's faces

These properties make the embeddings suitable for:
- **Verification**: Determining if two faces belong to the same person by calculating the distance between embeddings
- **Classification**: Training classifiers (like SVM) to identify people from their face embeddings
- **Clustering**: Grouping similar faces together

Sources: [docs/index.md:79-108](), [openface/openfacenet.py:173-174]()

## Integration with Applications

OpenFace provides several application interfaces that use the core components:

| Application | Purpose | Core Components Used |
|-------------|---------|----------------------|
| `compare.py` | Compare two face images and compute similarity | AlignDlib, TorchNeuralNet |
| `classifier.py` | Train and use a classifier for face recognition | AlignDlib, TorchNeuralNet, SVM |
| Web Demo | Real-time face recognition via web interface | AlignDlib, TorchNeuralNet, WebSockets |
| `batch-represent` | Generate embeddings for a batch of images | AlignDlib, TorchNeuralNet |

Sources: [README.md:41-53]()

## Dependencies and Technology Stack

OpenFace relies on several key libraries and technologies:

| Component | Technology | Purpose |
|-----------|------------|---------|
| Face Detection | dlib | Detect faces in images |
| Image Processing | OpenCV | Image transformations and manipulations |
| Neural Network (Legacy) | Torch/Lua | Neural network implementation |
| Neural Network (Modern) | PyTorch | Alternative neural network implementation |
| Data Processing | NumPy, SciPy | Numerical and scientific computing |
| Machine Learning | scikit-learn | Classification and machine learning tools |

Sources: [requirements.txt:1-9](), [setup.py:1-10]()

## Implementation Considerations

### Performance Factors

The performance of the OpenFace system is affected by several factors:

1. **Face detection quality**: Poor detection leads to misaligned faces
2. **Image quality**: Low resolution or poor lighting can affect recognition
3. **Computing resources**: Neural network processing may require GPU acceleration for real-time applications
4. **Database size**: Larger databases require more efficient similarity search algorithms

### Backend Options

OpenFace provides two backend options for the neural network:
1. **Lua/Torch** (through subprocess): Original implementation
2. **PyTorch** (native Python): More recent implementation with better integration

Both backends produce compatible 128-dimensional embeddings.

Sources: [openface/torch_neural_net.py:34-206](), [openface/openfacenet.py:98-175](), [openface/torch_neural_net.lutorpy.py:39-114]()

## Summary

The OpenFace architecture follows a modular pipeline design that separates face detection, alignment, and feature extraction into distinct components. This allows for flexibility in deployment and integration with various applications. The core strength of the system lies in its ability to convert face images into compact 128-dimensional embeddings that enable accurate face recognition with simple distance-based comparisons.

The system is designed to be used as a library in custom applications or through the provided demo applications for common face recognition tasks.

---

# Page: Features and Capabilities

# Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [api-docs/conf.py](api-docs/conf.py)
- [docs/index.md](docs/index.md)
- [docs/release-notes.md](docs/release-notes.md)
- [evaluation/lfw.py](evaluation/lfw.py)

</details>



This page details the key features and capabilities of OpenFace, a free and open source face recognition library using deep neural networks. This document covers the core functionality, supported operations, and available tools within the OpenFace system. For information about system architecture and how components interact, see [System Architecture](#1.1). For installation instructions, see [Installation and Setup](#2).

## Core Face Recognition Pipeline

OpenFace implements a complete face recognition pipeline consisting of the following stages:

1. **Face Detection**: Detects faces in input images using pre-trained models
2. **Face Alignment**: Aligns detected faces to a standard pose
3. **Feature Extraction**: Generates 128-dimensional face embeddings via neural networks
4. **Face Verification/Recognition**: Compares or classifies face embeddings

The pipeline transforms raw images containing faces into a numerical representation (embedding) that can be used for various recognition tasks.

```mermaid
flowchart TD
    A["Input Image"] --> B["Face Detection (dlib)"]
    B --> C["Face Alignment (AlignDlib)"]
    C --> D["Neural Network Feature Extraction"]
    D --> E["128-D Face Embedding"]
    
    E --> F1["Face Verification"]
    E --> F2["Face Classification"]
    
    subgraph "Core Operations"
        B -.- Detect["detect_faces()"]
        C -.- Align["align_face()"]
        D -.- Forward["forward_pass()"]
        F1 -.- Compare["compute_distance()"]
        F2 -.- Classify["classify_face()"]
    end
```

Sources: [README.md:40-53](), [docs/index.md:78-108]()

## Face Detection and Alignment

OpenFace leverages external libraries for initial face detection and provides its own alignment capabilities:

- **Detection Methods**:
  - dlib's HOG-based face detector (default)
  - OpenCV's Haar cascade detector (alternative)
  
- **Alignment Features** (via AlignDlib):
  - Facial landmark detection (68 points)
  - Real-time pose estimation
  - Affine transformation for face normalization
  - Standardized face positioning (eyes and bottom lip)

The alignment process ensures that facial features appear in consistent positions, which is critical for the subsequent neural network processing.

```mermaid
flowchart LR
    A["Input Image"] --> B["dlib Face Detector"]
    B --> C["Facial Landmark Detection"]
    C --> D["Pose Estimation"]
    D --> E["Affine Transformation"]
    E --> F["Aligned Face"]
    
    subgraph "AlignDlib"
        C
        D
        E
    end
```

Sources: [docs/index.md:84-94]()

## Neural Network Architecture and Face Embeddings

The core of OpenFace is its neural network that transforms aligned face images into 128-dimensional embeddings:

- **Neural Network Model**:
  - Implements a modified FaceNet architecture
  - Uses deep convolutional neural networks
  - Trained using triplet loss function

- **Face Embedding Properties**:
  - 128-dimensional unit hypersphere representation
  - Euclidean distance between embeddings correlates with face similarity
  - Optimized for recognition and clustering tasks

```mermaid
flowchart TD
    A["Aligned Face"] --> B["OpenFaceNet/TorchNeuralNet"]
    B --> C["128-D Face Embedding"]
    
    C --> D1["Face Comparison"]
    C --> D2["Face Classification"]
    C --> D3["Face Clustering"]
    
    subgraph "Face Embedding Operations"
        D1 --> E1["Distance Computation"]
        D2 --> E2["SVM Classification"]
        D3 --> E3["k-means/DBSCAN Clustering"]
    end
```

Sources: [docs/index.md:95-101](), [README.md:40-53]()

## Applications and Demos

OpenFace includes several ready-to-use applications for different face recognition tasks:

| Application | File Path | Description |
|-------------|-----------|-------------|
| Face Comparison | demos/compare.py | Compare two face images and compute similarity |
| Face Classification | demos/classifier.py | Train a classifier on face embeddings and predict identities |
| Real-time Recognition | demos/classifier_webcam.py | Perform face recognition on webcam streams |
| Web Demo | demos/web | Browser-based interface for real-time recognition |
| Network Visualization | demos/vis-outputs.lua | Visualize neural network activations |
| Batch Processing | batch-represent | Generate embeddings for large image datasets |

The demos showcase OpenFace's capabilities and provide examples for custom applications.

```mermaid
flowchart LR
    subgraph "OpenFace Core"
        A["Neural Network"]
        B["Face Alignment"]
    end
    
    subgraph "Demo Applications"
        C["compare.py"]
        D["classifier.py"]
        E["classifier_webcam.py"]
        F["Web Demo"]
        G["vis-outputs.lua"]
        H["batch-represent"]
    end
    
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    
    B --> C
    B --> D
    B --> E
    B --> F
```

Sources: [README.md:40-53]()

## Training and Evaluation Capabilities

OpenFace provides comprehensive tools for training new models and evaluating their performance:

- **Training Features**:
  - Triplet loss training implementation
  - Data augmentation support
  - Training configuration via opts.lua
  - Model definition via model.lua
  - Dataset handling via dataset.lua

- **Evaluation Features**:
  - LFW (Labeled Faces in the Wild) benchmark evaluation
  - ROC curve generation
  - Accuracy metrics calculation
  - Classification performance testing

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        A["Raw Images"] --> B["align-dlib.py"]
        B --> C["Aligned Face Dataset"]
        C --> D["training/main.lua"]
        D --> E["Triplet Loss Training"]
        E --> F["Trained Model"]
    end
    
    subgraph "Evaluation Pipeline"
        F --> G["batch-represent"]
        G --> H["Face Embeddings"]
        H --> I["evaluation/lfw.py"]
        I --> J["Accuracy/ROC Curves"]
    end
```

Sources: [evaluation/lfw.py:1-313](), [README.md:49-53]()

## Performance and Accuracy

OpenFace provides state-of-the-art performance for an open-source face recognition system:

- **Accuracy Metrics**:
  - Performance evaluated on LFW benchmark
  - Comparable to other academic face recognition systems
  - ROC curves and AUC metrics available

- **Computational Performance**:
  - Support for both CPU and GPU execution via Torch
  - Real-time capabilities on modern hardware
  - Docker deployment with optimized configuration

The evaluation system allows users to benchmark OpenFace against other face recognition systems and measure the impact of custom modifications.

```mermaid
flowchart LR
    A["OpenFace Models"] --> B["LFW Benchmark"]
    B --> C["Accuracy Metrics"]
    C --> D["ROC Curves"]
    
    subgraph "Compared Systems"
        E["Human Performance"]
        F["DeepFace"]
        G["OpenBR"]
        H["Eigenfaces"]
    end
    
    E --> B
    F --> B
    G --> B
    H --> B
```

Sources: [evaluation/lfw.py:185-311](), [docs/index.md:59-66]()

## Deployment Options

OpenFace can be deployed in several ways to suit different use cases:

- **Docker Container**:
  - Modern environment Dockerfile
  - Legacy environment with opencv-dlib-torch.Dockerfile
  - CI/CD pipeline integration

- **Python Package**:
  - Core functionality accessible via Python API
  - Integration with existing Python applications

- **Web Service**:
  - Browser-based demo application
  - Real-time video processing capabilities

```mermaid
flowchart TD
    A["OpenFace Codebase"] --> B["Docker Deployment"]
    A --> C["Python Package"]
    A --> D["Web Service"]
    
    subgraph "Docker Options"
        B --> E["Modern Environment"]
        B --> F["Legacy Environment"]
    end
    
    subgraph "Python Integration"
        C --> G["AlignDlib"]
        C --> H["TorchNeuralNet"]
        C --> I["Custom Applications"]
    end
    
    subgraph "Web Features"
        D --> J["Real-time Recognition"]
        D --> K["Visualization"]
    end
```

Sources: [README.md:40-53](), [docs/release-notes.md:19-22]()

## Utility Tools

OpenFace includes several utility tools to facilitate working with face recognition:

| Tool | Description |
|------|-------------|
| util/profile-pipeline.py | Measure performance of the recognition pipeline |
| util/prune-dataset.py | Process and clean facial datasets |
| batch-represent | Generate embeddings for image batches |
| evaluation/lfw.py | Evaluate model accuracy on LFW dataset |
| evaluation/classification.py | Test classification performance |

These utilities help with processing datasets, evaluating performance, and optimizing the system for specific use cases.

Sources: [README.md:40-53](), [docs/release-notes.md:1-37]()

## Technical Specifications

OpenFace has the following technical specifications:

| Feature | Specification |
|---------|---------------|
| Face Embedding Dimensionality | 128 dimensions |
| Neural Network Framework | Torch/PyTorch |
| Face Detection Library | dlib (primary), OpenCV (alternative) |
| Classification Method | SVM (default for demos) |
| Training Method | Triplet Loss |
| License | Apache 2.0 |
| Programming Languages | Python, Lua |
| Hardware Support | CPU, CUDA GPU acceleration |

Sources: [README.md:76-84](), [docs/index.md:187-196](), [api-docs/conf.py:1-73]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [conversion/convert_to_pytorch.py](conversion/convert_to_pytorch.py)
- [docs/setup.md](docs/setup.md)
- [docs/usage.md](docs/usage.md)
- [opencv-dlib-torch.Dockerfile](opencv-dlib-torch.Dockerfile)

</details>



This document provides comprehensive instructions for installing and configuring OpenFace, a face recognition library. It covers three installation methods (Docker, manual, and conda) with step-by-step procedures suitable for Linux and OSX systems. For information about OpenFace's overall architecture, see [System Architecture](#1.1).

## Installation Overview

OpenFace requires several major dependencies and pre-trained models to function properly. The installation process varies depending on your preferred method, but all approaches require downloading specific models after the core components are installed.

```mermaid
flowchart TD
    subgraph "Installation Methods"
        A["Docker Installation"] --> D["Download Models"]
        B["Manual Installation"] --> D
        C["Conda Installation"] --> D
    end
    
    subgraph "Required Dependencies" 
        E["OpenCV"] 
        F["dlib"]
        G["Torch"]
        H["Python Libraries"]
    end
    
    D --> I["Test Installation"]
    
    B --> E
    B --> F
    B --> G
    B --> H
```

Sources: [docs/setup.md:1-14](), [Dockerfile:1-42]()

## Prerequisites

Before installing OpenFace, ensure your system meets the following requirements:

- **Operating System**: Linux (Ubuntu 14.04 recommended) or OSX 10.10
- **Architecture**: 64-bit x86 (see warning for other architectures)
- **Python**: Python 2.7 (required by OpenCV and dlib dependencies)
- **Git**: Required to clone the repository and submodules

> **Warning**: OpenFace has been primarily tested on 64-bit x86 systems. Other architectures may require additional configuration or may not work properly.

Sources: [docs/setup.md:11-17]()

## Installation Methods

OpenFace can be installed using one of three methods, with Docker being the strongly recommended option for most users.

### Docker Installation (Recommended)

The Docker installation is the quickest and most reliable method for setting up OpenFace, especially for users without experience building Linux software from source.

```mermaid
flowchart LR
    subgraph "Docker Installation"
        direction TB
        A["Pull Docker Image"] --> B["Run Container"]
        B --> C["Access OpenFace"]
        
        D["Build Custom Image"] --> E["Run Custom Container"]
        E --> C
    end
    
    subgraph "Container Components"
        F["OpenFace Library"]
        G["Demo Applications"]
        H["Pre-trained Models"]
        I["Web Server"]
    end
    
    C --> F
    C --> G
    C --> H
    C --> I
```

#### Pre-built Docker Image

The simplest approach is to use the pre-built Docker image:

1. Pull the OpenFace Docker image:
   ```
   docker pull bamos/openface
   ```

2. Run the container:
   ```
   docker run -p 9000:9000 -p 8000:8000 -t -i bamos/openface /bin/bash
   ```

3. Test the installation:
   ```
   cd /root/openface
   ./demos/compare.py images/examples/{lennon*,clapton*}
   ./demos/classifier.py infer models/openface/celeb-classifier.nn4.small2.v1.pkl ./images/examples/carell.jpg
   ```

4. Run the web demo (optional):
   ```
   ./demos/web/start-servers.sh
   ```

Sources: [docs/setup.md:23-44](), [Dockerfile:1-42]()

#### Building a Custom Docker Image

If you need to customize the installation or are using the latest code from the repository:

1. Clone the repository with submodules:
   ```
   git clone --recursive https://github.com/cmusatyalab/openface.git
   cd openface
   ```

2. Build the Docker image:
   ```
   docker build -t openface .
   ```

3. Run the container:
   ```
   docker run -p 9000:9000 -p 8000:8000 -t -i openface /bin/bash
   ```

4. Test the installation as described above.

Sources: [docs/setup.md:47-61](), [Dockerfile:1-42]()

#### Docker in OSX

OSX users need to follow additional steps to use Docker:

1. Install Docker for Mac following the official [Docker Mac OSX Installation Guide](https://docs.docker.com/installation/mac/).

2. Create a Docker machine with sufficient memory:
   ```
   docker-machine create --driver virtualbox --virtualbox-memory 4096 default
   eval $(docker-machine env default)
   ```

> **Note**: Allocating at least 4GB of memory is crucial to avoid out-of-memory errors during batch processing.

Sources: [docs/setup.md:63-86]()

### Manual Installation

For users who prefer to install OpenFace directly on their system without Docker:

```mermaid
flowchart TB
    A["Clone Repository"] --> B["Install System Dependencies"]
    B --> C["Install OpenCV"]
    C --> D["Install dlib"]
    D --> E["Install Torch"]
    E --> F["Install Torch Libraries"]
    F --> G["Install OpenFace"]
    G --> H["Download Models"]
    
    subgraph "Key Components"
        C
        D
        E
        G
    end
```

1. Clone the repository with submodules:
   ```
   git clone --recursive https://github.com/cmusatyalab/openface.git
   cd openface
   ```

2. Install system dependencies using your package manager.

3. Install Python dependencies:
   ```
   pip2 install numpy pandas scipy scikit-learn scikit-image
   ```

4. Install OpenCV 2.4.11:
   - Download from [GitHub](https://github.com/Itseez/opencv/archive/2.4.11.zip)
   - Follow the [build instructions](http://docs.opencv.org/doc/tutorials/introduction/linux_install/linux_install.html)

5. Install dlib v18.16:
   ```
   mkdir -p ~/src
   cd ~/src
   tar xf dlib-18.16.tar.bz2
   cd dlib-18.16/python_examples
   mkdir build
   cd build
   cmake ../../tools/python
   cmake --build . --config Release
   sudo cp dlib.so /usr/local/lib/python2.7/dist-packages
   ```

6. Install Torch:
   - Follow instructions from [torch.ch](http://torch.ch)
   - Install Torch dependencies:
     ```
     for NAME in dpnn nn optim optnet csvigo cutorch cunn fblualib torchx tds; do 
       luarocks install $NAME
     done
     ```

7. Install OpenFace:
   ```
   cd /path/to/openface
   sudo python2 setup.py install
   ```

8. Download pre-trained models:
   ```
   ./models/get-models.sh
   ```

Sources: [docs/setup.md:87-184]()

### Conda Installation

The conda installation method provides a cleaner approach using environment management:

1. Install Miniconda:
   ```
   wget https://repo.continuum.io/miniconda/Miniconda3-latest-Linux-x86_64.sh
   bash Miniconda3-latest-Linux-x86_64.sh
   ```

2. Create and activate a Python 2.7 environment:
   ```
   conda create --name openface python=2.7
   source activate openface
   ```

3. Install dependencies:
   ```
   conda config --add channels conda-forge
   conda install opencv numpy pandas scipy scikit-learn scikit-image dlib txaio twisted autobahn OpenSSL pyopenssl imagehash service_identity
   ```

4. Install Torch and its dependencies:
   ```
   git clone https://github.com/torch/distro.git ~/torch --recursive
   cd ~/torch; bash install-deps;
   ./install.sh
   for NAME in dpnn nn optim optnet csvigo cutorch cunn fblualib torchx tds; do 
     luarocks install $NAME
   done
   ```

5. Install OpenFace:
   ```
   git clone https://github.com/cmusatyalab/openface.git ~/openface
   cd ~/openface
   python setup.py install
   ```

6. Download models:
   ```
   ./models/get-models.sh
   ```

Sources: [docs/setup.md:186-214]()

## Dependency Architecture

OpenFace's dependencies form a layered structure, with each component serving specific functions in the face recognition pipeline:

```mermaid
graph TB
    subgraph "OpenFace System"
        A["OpenFace Library"]
    end
    
    subgraph "Core Dependencies"
        B["dlib"]
        C["Torch/PyTorch"]
        D["OpenCV"]
    end
    
    subgraph "Python Ecosystem"
        E["NumPy"]
        F["SciPy"]
        G["scikit-learn"]
        H["scikit-image"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    
    B -- "Face Detection and\nLandmark Detection" --> A
    C -- "Neural Network for\nFace Embeddings" --> A
    D -- "Image Processing" --> A
```

Sources: [docs/setup.md:94-98](), [Dockerfile:5-29]()

## Post-Installation Model Download

After installing OpenFace, you must download the pre-trained models:

1. Run the model download script:
   ```
   ./models/get-models.sh
   ```

This downloads:
- OpenFace neural network models trained on CASIA-WebFace and FaceScrub
- dlib's pre-trained model for face landmark detection

This requires approximately 200MB of network traffic.

Sources: [docs/setup.md:179-184](), [Dockerfile:36-40]()

## Testing the Installation

After installing OpenFace and downloading the required models, verify your installation with:

```
./demos/classifier.py infer models/openface/celeb-classifier.nn4.small2.v1.pkl ./images/examples/carell.jpg
```

A successful installation will display classification results for the test image.

For Docker installations, you can run a more comprehensive test:

```
./run-tests.sh
```

Sources: [docs/setup.md:56-61](), [docs/setup.md:213-214]()

## Converting Models Between Formats

OpenFace supports both Torch and PyTorch models. If you need to convert between these formats, use the conversion utility:

```mermaid
flowchart LR
    A["Torch Model (.t7)"] --> B["Conversion Script\n(convert_to_pytorch.py)"]
    B --> C["PyTorch Model (.pt)"]
```

The conversion process is handled by the script [conversion/convert_to_pytorch.py]().

Sources: [conversion/convert_to_pytorch.py:1-121]()

## Troubleshooting Common Issues

### Docker Memory Issues in OSX

Some users have reported errors like this when running batch-represent:

```
/root/torch/install/bin/luajit: /openface/batch-represent/dataset.lua:191: attempt to perform arithmetic on a nil value
```

This is typically caused by insufficient memory allocation. Make sure to create your Docker machine with at least 4GB of memory:

```
docker-machine create --driver virtualbox --virtualbox-memory 4096 default
```

### Python Version Issues

In OSX, you may need to change Python hashbangs from `python2` to `python` in scripts. 

### dlib Installation Issues in OSX

If you encounter `Fatal Python error: PyThreadState_Get: no current thread` in OSX, you may need to rebuild Python and boost-python as noted in GitHub issue #21.

Sources: [docs/setup.md:75-85](), [docs/setup.md:9-10](), [docs/setup.md:135-139]()

---

# Page: Docker Installation

# Docker Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [conversion/convert_to_pytorch.py](conversion/convert_to_pytorch.py)
- [docs/setup.md](docs/setup.md)
- [docs/usage.md](docs/usage.md)
- [opencv-dlib-torch.Dockerfile](opencv-dlib-torch.Dockerfile)

</details>



This page provides comprehensive instructions for installing and using OpenFace through Docker containers. Docker offers a convenient way to run OpenFace without dealing with complex dependency management, making it the recommended installation approach for most users, especially those unfamiliar with building Linux software from source.

For instructions on manually installing OpenFace without Docker, see [Manual Installation](#2.2).

## Why Use Docker?

Docker provides several benefits for OpenFace deployment:

1. Consistent environment with all dependencies pre-configured
2. Simplified installation across different platforms
3. Isolation from system libraries and dependencies
4. Easy setup for both CPU-only and CUDA-accelerated configurations

```mermaid
flowchart LR
    subgraph "Host System"
        A["User Applications"]
    end
    
    subgraph "Docker Container"
        B["OpenFace"]
        C["TorchNeuralNet"]
        D["AlignDlib"]
        E["Python/Torch Dependencies"]
        F["Pre-trained Models"]
        
        B --- C
        B --- D
        C --- E
        D --- E
        B --- F
    end
    
    A --"API Calls"--> B
    A --"Web Interface"--> B
```

Sources: [docs/setup.md:6-9](), [Dockerfile:1-42]()

## Docker Installation Options

OpenFace provides two main methods for Docker installation:

1. **Automated Docker Build** (Recommended): Using a pre-built image from Docker Hub
2. **Building from Source**: Building a Docker container from a local copy of OpenFace

### Option 1: Using Pre-built Docker Image

The quickest way to get started with OpenFace is by using the pre-built Docker image from Docker Hub.

```mermaid
sequenceDiagram
    participant "User" as U
    participant "Docker" as D
    participant "Docker Hub" as DH
    participant "OpenFace Container" as OC
    
    U->>D: "docker pull bamos/openface"
    D->>DH: "Request image"
    DH-->>D: "Download image"
    U->>D: "docker run -p 9000:9000 -p 8000:8000 -t -i bamos/openface /bin/bash"
    D->>OC: "Create and start container"
    OC-->>U: "Interactive bash shell"
    U->>OC: "cd /root/openface"
    U->>OC: "Run OpenFace demos"
```

#### Step-by-step instructions:

1. Install Docker on your system (if not already installed)
2. Pull the OpenFace Docker image:
   ```bash
   docker pull bamos/openface
   ```
3. Run the container:
   ```bash
   docker run -p 9000:9000 -p 8000:8000 -t -i bamos/openface /bin/bash
   ```
4. Inside the container, navigate to the OpenFace directory:
   ```bash
   cd /root/openface
   ```
5. Run demos (examples):
   ```bash
   ./demos/compare.py images/examples/{lennon*,clapton*}
   ./demos/classifier.py infer models/openface/celeb-classifier.nn4.small2.v1.pkl ./images/examples/carell.jpg
   ./demos/web/start-servers.sh
   ```

This approach doesn't require a local copy of the OpenFace repository, as the image already contains all the necessary code and models.

Sources: [docs/setup.md:29-44]()

### Option 2: Building a Docker Container from Source

This method builds a Docker container from a locally checked-out copy of OpenFace. This approach is useful when you need to modify the OpenFace code or have specific customization requirements.

```mermaid
flowchart TD
    A["Clone OpenFace Repository"] --> B["Check out git submodules"]
    B --> C["Build Docker Container"]
    C --> D["Run Docker Container"]
    D --> E["Run Tests and Demos"]
    
    subgraph "Build Process"
        C --> C1["Install OS Dependencies"]
        C1 --> C2["Install Python Requirements"]
        C2 --> C3["Download Pre-trained Models"]
    end
```

#### Step-by-step instructions:

1. Clone the OpenFace repository:
   ```bash
   git clone --recursive https://github.com/cmusatyalab/openface.git
   cd openface
   ```
   (If you didn't use `--recursive`, run: `git submodule init && git submodule update`)

2. Build the Docker container:
   ```bash
   docker build -t openface .
   ```

3. Run the container:
   ```bash
   docker run -p 9000:9000 -p 8000:8000 -t -i openface /bin/bash
   ```

4. Inside the container, verify the installation:
   ```bash
   cd /root/openface
   ./run-tests.sh
   ./demos/compare.py images/examples/{lennon*,clapton*}
   ./demos/classifier.py infer models/openface/celeb-classifier.nn4.small2.v1.pkl ./images/examples/carell.jpg
   ./demos/web/start-servers.sh
   ```

This process takes approximately 2 hours on a modern machine, as it involves building all the required dependencies.

Sources: [docs/setup.md:47-61](), [Dockerfile:1-42]()

## Docker Container Structure

The OpenFace Docker container is built on Ubuntu with CUDA support and includes all necessary dependencies for face recognition tasks. Here's an overview of its structure:

```mermaid
flowchart TD
    subgraph "OpenFace Docker Container"
        A["Base Image: NVIDIA CUDA"] --> B["System Dependencies"]
        B --> C["Python Environment"]
        C --> D["OpenFace Code"]
        D --> E["Pre-trained Models"]
        
        subgraph "Main Components"
            D1["Face Detection & Alignment"]
            D2["Neural Network"]
            D3["Demo Applications"]
            D4["Evaluation Tools"]
            
            D --> D1
            D --> D2
            D --> D3
            D --> D4
        end
    end
    
    F["Host System"] <--> |"Ports 8000/9000"| D3
```

### Container Components:

1. **Base Image**: NVIDIA CUDA 11.8.0 with cuDNN 8 on Ubuntu 22.04
2. **System Dependencies**: Build tools, Python, OpenCV, Boost libraries, etc.
3. **Pre-trained Models**: Downloaded during container build
4. **Exposed Ports**:
   - 8000: Web demo UI
   - 9000: WebSocket server for real-time processing

The Dockerfile installs all necessary dependencies and configures the environment for running OpenFace.

Sources: [Dockerfile:1-42]()

## Platform-specific Considerations

### Docker in OSX

Using Docker in macOS requires additional setup steps:

1. Follow the [Docker Mac OSX Installation Guide](https://docs.docker.com/installation/mac/)
2. Create a Docker machine with sufficient memory:
   ```bash
   docker-machine create --driver virtualbox --virtualbox-memory 4096 default
   eval $(docker-machine env default)
   ```

### Memory Issues in OSX

Some users have reported memory-related failures in OpenFace when running in Docker on macOS, particularly with the `batch-represent` tool:

```
/root/torch/install/bin/luajit: /openface/batch-represent/dataset.lua:191: attempt to perform arithmetic on a nil value
```

This is typically caused by insufficient memory allocation to the Docker virtual machine. Ensure you've created your Docker machine with at least 4GB of memory using the `--virtualbox-memory 4096` flag as shown above.

Sources: [docs/setup.md:63-86]()

## Legacy Docker Support

For users who need compatibility with older systems, OpenFace provides a legacy Dockerfile (`opencv-dlib-torch.Dockerfile`) that builds from a base Ubuntu 14.04 image. This container builds OpenCV, dlib, and Torch from source rather than using pre-built packages.

```mermaid
flowchart TD
    A["Base Image: Ubuntu 14.04"] --> B["Install System Dependencies"]
    B --> C["Build Torch"]
    C --> D["Build OpenCV 2.4.11"]
    D --> E["Build dlib 19.0"]
    
    subgraph "Legacy Build Process"
        C1["Install Torch Dependencies"]
        C2["Clone Torch Repository"]
        C3["Build and Install Torch"]
        
        C --> C1
        C1 --> C2
        C2 --> C3
    end
```

Note that the legacy Dockerfile should be built from an OSX Docker machine for maximum compatibility, as noted in the comments of the Dockerfile.

Sources: [opencv-dlib-torch.Dockerfile:1-84]()

## Docker Port Configuration

The OpenFace Docker container exposes two main ports:

| Port | Purpose |
|------|---------|
| 8000 | Web UI for interactive demos |
| 9000 | WebSocket server for real-time processing |

When running the container, map these ports to your host system using the `-p` flag:

```bash
docker run -p 9000:9000 -p 8000:8000 -t -i bamos/openface /bin/bash
```

After starting the web servers with `./demos/web/start-servers.sh`, you can access the web UI by navigating to `http://localhost:8000` in your browser.

Sources: [Dockerfile:42](), [docs/setup.md:38-44]()

## Troubleshooting

### Common Issues

1. **Container won't build**: Ensure you have sufficient disk space and memory
2. **Missing models**: If pre-trained models are missing, run the model download script manually:
   ```bash
   ./models/get-models.sh
   ```
3. **Port conflicts**: If ports 8000 or 9000 are already in use on your host system, map to different ports:
   ```bash
   docker run -p 8888:8000 -p 9999:9000 -t -i bamos/openface /bin/bash
   ```

### Git Submodules

If you're building from source and encounter missing files, ensure you've properly checked out the git submodules:

```bash
git submodule init && git submodule update
```

Sources: [docs/setup.md:19-21](), [docs/setup.md:47-51]()

## Conclusion

Docker provides the most straightforward way to get started with OpenFace, eliminating potential installation and dependency issues. The pre-built Docker image is recommended for most users, while building from source offers more flexibility for advanced users or developers.

After installation, refer to [Demo Applications](#4) for information about using the various face recognition capabilities provided by OpenFace.

---

# Page: Manual Installation

# Manual Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/setup.md](docs/setup.md)
- [docs/usage.md](docs/usage.md)

</details>



This page provides detailed instructions for installing OpenFace and its dependencies directly on your system without using containers. For those who prefer using Docker, please refer to [Docker Installation](#2.1).

## Overview

Manual installation gives you more control over the environment but requires more technical knowledge than the Docker approach. This guide is for Linux and macOS users, as OpenFace has been primarily tested on Ubuntu 14.04 and macOS 10.10.

```mermaid
flowchart TD
    A["Prerequisites Check"] --> B["Install System Dependencies"]
    B --> C["Install Python Libraries"]
    C --> D["Install OpenCV"]
    D --> E["Install dlib"]
    E --> F["Install Torch"]
    F --> G["Install OpenFace"]
    G --> H["Download Pre-trained Models"]
    H --> I["Verify Installation"]
```

Sources: [docs/setup.md:87-89]()

## Platform Compatibility

### Supported Platforms
- **Linux** (particularly Ubuntu 14.04)
- **macOS** (10.10+)

### Warning for Non-Standard Architectures
OpenFace is designed for 64-bit x86 architectures. Installation on other architectures (like ARM) may require additional configuration and troubleshooting.

Sources: [docs/setup.md:11-17]()

## Prerequisites

Before starting the installation, ensure you have:

1. Git installed
2. Python 2.7 (required for OpenCV and dlib compatibility)
3. C++ build tools (gcc/g++, make, cmake)
4. Administrator/sudo access

```mermaid
graph TD
    subgraph "OpenFace Dependencies"
        A["Python 2.7"] --> B["OpenCV 2.4.11"]
        A --> C["dlib v18.16"]
        A --> D["Torch"]
        D --> E["Torch Packages"]
        A --> F["Python Libraries"]
        F1["numpy"] -.-> F
        F2["pandas"] -.-> F
        F3["scipy"] -.-> F
        F4["scikit-learn"] -.-> F
        F5["scikit-image"] -.-> F
    end

    subgraph "Installation Process"
        G["Git Submodules"] --> H["System Setup"]
        H --> I["Dependencies Installation"]
        I --> J["OpenFace Installation"]
        J --> K["Model Download"]
    end
```

Sources: [docs/setup.md:92-97]()

## Installation Steps

### 1. Check Out Git Submodules

Clone the repository with submodules:

```
git clone --recursive https://github.com/cmusatyalab/openface.git
```

Or if you've already cloned the repository:

```
git submodule init && git submodule update
```

Sources: [docs/setup.md:19-21]()

### 2. Python Dependencies

Install the required Python packages:

```
pip2 install numpy pandas scipy scikit-learn scikit-image
```

Sources: [docs/setup.md:97]()

### 3. OpenCV Installation

OpenFace requires OpenCV 2.4.11:

1. Download [OpenCV 2.4.11](https://github.com/Itseez/opencv/archive/2.4.11.zip)
2. Extract and build following the [OpenCV build instructions](http://docs.opencv.org/doc/tutorials/introduction/linux_install/linux_install.html)

Sources: [docs/setup.md:101-104]()

### 4. dlib Installation

Two options are available for installing dlib:

#### Option A: Install from PyPI (Easier)
```
pip2 install dlib
```

#### Option B: Build from source (Better performance with AVX support)

```
mkdir -p ~/src
cd ~/src
tar xf dlib-18.16.tar.bz2
cd dlib-18.16/python_examples
mkdir build
cd build
cmake ../../tools/python
cmake --build . --config Release
sudo cp dlib.so /usr/local/lib/python2.7/dist-packages
```

For macOS, use `site-packages` instead of `dist-packages` in the last command.

After installation, verify by running Python and importing the libraries:
```python
import cv2
import dlib
```

Sources: [docs/setup.md:106-133]()

### 5. Torch Installation

1. Install Torch from the [official website](http://torch.ch/)
2. Install required Lua packages:

```
for NAME in dpnn nn optim optnet csvigo cutorch cunn fblualib torchx tds; do 
    luarocks install $NAME
done
```

Note: Some packages are only needed for specific use cases:
- `cutorch` and `cunn`: Only needed if using CUDA
- `fblualib`, `tds`, `torchx`, and `optnet`: Required for training new models

Sources: [docs/setup.md:142-167]()

### 6. OpenFace Installation

For macOS users, additional setup is required:
```
# For macOS only
brew install findutils coreutils
```

From the root OpenFace directory:
```
sudo python2 setup.py install
```

Sources: [docs/setup.md:169-177]()

### 7. Download Pre-trained Models

Run the provided script to download pre-trained models:
```
./models/get-models.sh
```

This downloads:
- Pre-trained OpenFace models (trained on CASIA-WebFace and FaceScrub)
- dlib's pre-trained face landmark detection model
- Note: This will download approximately 200MB of data

Sources: [docs/setup.md:179-183]()

## Alternative Installation: Using Conda

For users of Anaconda/Miniconda, an alternative installation method is available:

```mermaid
flowchart TD
    A["Install Miniconda"] --> B["Create Python 2.7 Environment"]
    B --> C["Install Dependencies via Conda"]
    C --> D["Install Torch Separately"]
    D --> E["Install OpenFace"]
    E --> F["Download Models"]
```

### Step-by-Step Conda Installation

1. **Install Miniconda**:
   ```
   wget https://repo.continuum.io/miniconda/Miniconda3-latest-Linux-x86_64.sh
   bash Miniconda3-latest-Linux-x86_64.sh
   ```

2. **Create Python 2.7 environment**:
   ```
   conda create --name openface python=2.7
   source activate openface
   ```

3. **Install dependencies**:
   ```
   conda config --add channels conda-forge
   conda install opencv numpy pandas scipy scikit-learn scikit-image dlib txaio twisted autobahn OpenSSL pyopenssl imagehash service_identity
   ```

4. **Install Torch and dependencies** (in a new terminal):
   ```
   git clone https://github.com/torch/distro.git ~/torch --recursive
   cd ~/torch
   bash install-deps
   ./install.sh
   for NAME in dpnn nn optim optnet csvigo cutorch cunn fblualib torchx tds; do 
       luarocks install $NAME
   done
   ```

5. **Install OpenFace**:
   ```
   source activate openface
   git clone https://github.com/cmusatyalab/openface.git ~/openface
   cd ~/openface
   python setup.py install
   ./models/get-models.sh
   ```

Sources: [docs/setup.md:186-213]()

## Verification

To verify your installation, run the celebrity classifier example:

```
./demos/classifier.py infer models/openface/celeb-classifier.nn4.small2.v1.pkl ./images/examples/carell.jpg
```

If the command runs successfully and outputs a classification result, your installation is working correctly.

For a basic API usage example:

```python
import openface

align = openface.AlignDlib("models/dlib/shape_predictor_68_face_landmarks.dat")
net = openface.TorchNeuralNet("models/openface/nn4.small2.v1.t7", 96)

# Process image
bb = align.getLargestFaceBoundingBox(img)
alignedFace = align.align(96, img, bb, landmarkIndices=openface.AlignDlib.OUTER_EYES_AND_NOSE)
rep = net.forward(alignedFace)
```

Sources: [docs/setup.md:212-213](), [docs/usage.md:10-27]()

## System Component Integration

After installation, here's how the various components fit together in the OpenFace system:

```mermaid
graph LR
    subgraph "Manual Installation Components"
        A["Python 2.7"] --> B["OpenCV 2.4.11"]
        A --> C["dlib v18.16"]
        A --> D["Torch"]
        
        B --> E["AlignDlib"]
        C --> E
        D --> F["TorchNeuralNet"]
        
        E --> G["OpenFace Library"]
        F --> G
        
        G --> H1["compare.py"]
        G --> H2["classifier.py"]
        G --> H3["Web Demo"]
    end
    
    subgraph "Pre-trained Models"
        I["Face Landmark Models"] --> E
        J["Neural Network Models"] --> F
        K["Classifier Models"] --> H2
    end
```

Sources: [docs/setup.md](), [docs/usage.md:10-27]()

## Troubleshooting

### Common Issues

#### dlib Import Failures in macOS
If you encounter `Fatal Python error: PyThreadState_Get: no current thread` when importing dlib in macOS, you may need to rebuild Python and boost-python as mentioned in [docs/setup.md:135-139]().

#### Torch Package Installation Failures
If installing Torch packages fails, try installing them individually to identify which one is causing problems. Not all packages are required for basic functionality.

#### Python Path Issues
Ensure that the installed libraries are in your Python path. You can check with:
```python
import sys
print(sys.path)
```

Sources: [docs/setup.md:135-139]()

---

# Page: Models and Configuration

# Models and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [demos/sphere.py](demos/sphere.py)
- [docs/demo-4-sphere.md](docs/demo-4-sphere.md)
- [docs/models-and-accuracies.md](docs/models-and-accuracies.md)
- [models/get-models.sh](models/get-models.sh)
- [tests/__init__.py](tests/__init__.py)

</details>



This page provides detailed information about the pre-trained models used by OpenFace and how to configure them properly. It covers model downloading, verification, performance characteristics, and configuration options. For information about training custom models, see [Training](#5).

## 1. Overview of OpenFace Models

OpenFace relies on two main types of models to perform face recognition:

1. **Face Detection and Alignment Models** - Used to locate faces in images and identify facial landmarks
2. **Neural Network Models** - Used to generate face embeddings (vector representations of faces)

```mermaid
flowchart LR
    subgraph "Model Types"
        A["Face Detection & Alignment Models"]
        B["Neural Network Models"]
    end
    
    subgraph "Model Sources"
        C["dlib"]
        D["OpenFace"]
    end
    
    subgraph "Model Functions"
        E["Detect Faces"]
        F["Find Landmarks"]
        G["Generate Embeddings"]
    end
    
    A --> C
    B --> D
    
    A --> E
    A --> F
    B --> G
    
    H["Input Image"] --> E
    E --> F
    F --> G
    G --> I["Face Embedding Vector"]
```

Sources: [.travis.yml:25-28](), [models/get-models.sh:20-48](), [docs/models-and-accuracies.md:11-19]()

## 2. Required Models

OpenFace requires the following models to function properly:

### 2.1 dlib Models

1. **Face Landmark Predictor**: `shape_predictor_68_face_landmarks.dat`
   - Used for facial landmark detection
   - Identifies 68 points on a face for precise alignment

2. **Face Detector**: `mmod_human_face_detector.dat`
   - Used for face detection in images
   - More recent addition to the dlib toolset

### 2.2 OpenFace Neural Network Models

1. **Primary Neural Network Model**: `nn4.small2.v1.t7` (Torch format)
   - Default model used for generating face embeddings
   - Also available as `nn4.small2.v1.pt` (PyTorch format)

2. **Celebrity Classifier Model**: `celeb-classifier.nn4.small2.v1.pkl`
   - Pre-trained classifier for identifying celebrities

```mermaid
graph TD
    subgraph "Required Models"
        subgraph "dlib Models"
            A["shape_predictor_68_face_landmarks.dat"]
            B["mmod_human_face_detector.dat"]
        end
        
        subgraph "OpenFace Models"
            C["nn4.small2.v1.t7/pt"]
            D["celeb-classifier.nn4.small2.v1.pkl"]
        end
    end
    
    E["Face Detection"] --> B
    F["Face Alignment"] --> A
    G["Feature Extraction"] --> C
    H["Celebrity Recognition"] --> D
    
    I["AlignDlib"] --> A
    I --> B
    J["TorchNeuralNet"] --> C
```

Sources: [models/get-models.sh:20-74](), [docs/models-and-accuracies.md:20-33]()

## 3. Downloading Models

### 3.1 Automatic Download

The easiest way to download all required models is to use the provided script:

```bash
./models/get-models.sh
```

This script:
1. Creates necessary directories
2. Downloads all required models
3. Verifies model integrity through MD5 checksums

### 3.2 Manual Download

If you prefer to download models manually, you can get them from:

| Model | URL | MD5 Checksum |
|-------|-----|--------------|
| shape_predictor_68_face_landmarks.dat | http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2 | 73fde5e05226548677a050913eed4e04 |
| mmod_human_face_detector.dat | http://dlib.net/files/mmod_human_face_detector.dat.bz2 | 8d2d36a0ab9adb57f4a866252fd9f047 |
| nn4.small2.v1.t7 | https://storage.cmusatyalab.org/openface-models/nn4.small2.v1.t7 | c95bfd8cc1adf05210e979ff623013b6 |
| nn4.small2.v1.pt | https://storage.cmusatyalab.org/openface-models/nn4.small2.v1.pt | 8de23b5e35e49df171175d28847c67c4 |
| celeb-classifier.nn4.small2.v1.pkl | https://storage.cmusatyalab.org/openface-models/celeb-classifier.nn4.small2.v1.pkl | 199a2c0d32fd0f22f14ad2d248280475 |

Place downloaded models in the following directories:
- dlib models → `models/dlib/`
- OpenFace models → `models/openface/`

Sources: [models/get-models.sh:20-128](), [.travis.yml:24-30]()

## 4. Available Model Architectures

OpenFace provides multiple neural network architectures with different performance characteristics:

### 4.1 Model Definitions

| Model | Parameters | Size | Description |
|-------|------------|------|-------------|
| nn4.small2 | 3,733,968 | Smallest | Default model, best speed/accuracy trade-off |
| nn4.small1 | 5,579,520 | Medium | Slightly more accurate than nn4.small2 |
| nn4 | 6,959,088 | Large | More accurate but slower |
| nn2 | 7,472,144 | Largest | Original architecture, slower |

### 4.2 Pre-trained Model Versions

| Model | Alignment Method | Download |
|-------|------------------|----------|
| nn4.v1 | INNER_EYES_AND_BOTTOM_LIP | [Link](https://storage.cmusatyalab.org/openface-models/nn4.v1.t7) |
| nn4.v2 | OUTER_EYES_AND_NOSE | [Link](https://storage.cmusatyalab.org/openface-models/nn4.v2.t7) |
| nn4.small1.v1 | OUTER_EYES_AND_NOSE | [Link](https://storage.cmusatyalab.org/openface-models/nn4.small1.v1.t7) |
| nn4.small2.v1 | OUTER_EYES_AND_NOSE | [Link](https://storage.cmusatyalab.org/openface-models/nn4.small2.v1.t7) |

```mermaid
graph LR
    subgraph "Model Architectures"
        A["nn4.small2<br>(3.7M params)"] 
        B["nn4.small1<br>(5.6M params)"]
        C["nn4<br>(7.0M params)"]
        D["nn2<br>(7.5M params)"]
    end
    
    subgraph "Available Versions"
        E["nn4.v1"]
        F["nn4.v2"]
        G["nn4.small1.v1"]
        H["nn4.small2.v1"]
    end
    
    I["Speed"] --> A
    J["Accuracy"] --> D
    
    A --> H
    B --> G
    C --> E
    C --> F
```

Sources: [docs/models-and-accuracies.md:14-33]()

## 5. Model Performance

### 5.1 Processing Speed

Performance measured on an 8-core 3.70 GHz CPU and Tesla K40 GPU:

| Model | CPU Runtime | GPU Runtime |
|-------|-------------|-------------|
| nn4.v1 | 75.67 ms ± 19.97 ms | 21.96 ms ± 6.71 ms |
| nn4.v2 | 82.74 ms ± 19.96 ms | 20.82 ms ± 6.03 ms |
| nn4.small1.v1 | 69.58 ms ± 16.17 ms | 15.90 ms ± 5.18 ms |
| nn4.small2.v1 | 58.9 ms ± 15.36 ms | 13.72 ms ± 4.64 ms |

### 5.2 Accuracy

Accuracy on the LFW (Labeled Faces in the Wild) benchmark:

| Model | Accuracy | AUC (Area Under Curve) |
|-------|----------|------------------------|
| nn4.small2.v1 (Default) | 0.9292 ± 0.0134 | 0.973 |
| nn4.small1.v1 | 0.9210 ± 0.0160 | 0.973 |
| nn4.v2 | 0.9157 ± 0.0152 | 0.966 |
| nn4.v1 | 0.7612 ± 0.0189 | 0.853 |

Sources: [docs/models-and-accuracies.md:55-85]()

## 6. Model Configuration

### 6.1 Loading Models in Code

The face detection and alignment models are loaded through the `AlignDlib` class:

```python
import openface
align = openface.AlignDlib('path/to/shape_predictor_68_face_landmarks.dat')
```

The neural network model is loaded with the `TorchNeuralNet` class:

```python
import openface
net = openface.TorchNeuralNet('path/to/nn4.small2.v1.t7', imgDim=96, cuda=False)
```

### 6.2 Alignment Method Configuration

Different models require different alignment methods:

| Model | Required Alignment Method |
|-------|---------------------------|
| nn4.v1 | `AlignDlib.INNER_EYES_AND_BOTTOM_LIP` |
| nn4.v2 | `AlignDlib.OUTER_EYES_AND_NOSE` |
| nn4.small1.v1 | `AlignDlib.OUTER_EYES_AND_NOSE` |
| nn4.small2.v1 | `AlignDlib.OUTER_EYES_AND_NOSE` |

Example of aligning with the correct method:

```python
# For nn4.small2.v1
alignedFace = align.align(
    96, 
    rgbImg, 
    boundingBox, 
    landmarkIndices=openface.AlignDlib.OUTER_EYES_AND_NOSE
)
```

```mermaid
sequenceDiagram
    participant A as "Application Code"
    participant B as "AlignDlib"
    participant C as "TorchNeuralNet"
    participant D as "Model Files"
    
    A->>B: "Initialize(shapePredictor)"
    B->>D: "Load shape_predictor_68_face_landmarks.dat"
    
    A->>C: "Initialize(model, imgDim, cuda)"
    C->>D: "Load nn4.small2.v1.t7"
    
    A->>B: "getAllFaceBoundingBoxes(image)"
    B->>A: "Return detected faces"
    
    A->>B: "align(size, image, boundingBox, landmarkIndices)"
    B->>A: "Return aligned face"
    
    A->>C: "forward(alignedFace)"
    C->>A: "Return face embedding"
```

Sources: [demos/sphere.py:148-186](), [docs/models-and-accuracies.md:46-53]()

## 7. Special-Purpose Models

### 7.1 3D Visualization Model

A specialized 3D embedding model for visualization purposes is available:

- **3D Model**: `nn4.small2.3d.v1.t7`
- **Purpose**: Embeds faces onto a 3-dimensional sphere for visualization
- **Usage**: Useful for demonstrations and understanding the embedding space
- **Download URL**: https://storage.cmusatyalab.org/openface-models/nn4.small2.3d.v1.t7

Loading the 3D model:

```python
import openface
net = openface.TorchNeuralNet('path/to/nn4.small2.3d.v1.t7', imgDim=96, cuda=False)
```

Sources: [docs/demo-4-sphere.md:38-46](), [demos/sphere.py:157-162]()

## 8. Model Files Structure

The models directory structure is organized as follows:

```
models/
├── dlib/
│   ├── shape_predictor_68_face_landmarks.dat
│   └── mmod_human_face_detector.dat
└── openface/
    ├── nn4.small2.v1.t7
    ├── nn4.small2.v1.pt
    └── celeb-classifier.nn4.small2.v1.pkl
```

This organization is automatically created by the `get-models.sh` script and should be maintained for compatibility with the OpenFace library's default paths.

Sources: [models/get-models.sh:20-74]()

## 9. Model Formats and Compatibility

OpenFace neural network models are available in multiple formats:

- `.t7` - Torch7 format (original)
- `.pt` - PyTorch format

Both formats contain the same model architecture and weights but are compatible with different deep learning frameworks. The OpenFace library can work with either format, automatically selecting the appropriate loading mechanism.

Sources: [models/get-models.sh:58-67]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [conversion/test_luatorch.lua](conversion/test_luatorch.lua)
- [docs/index.md](docs/index.md)
- [docs/release-notes.md](docs/release-notes.md)
- [openface/__init__.py](openface/__init__.py)
- [openface/openfacenet.py](openface/openfacenet.py)
- [requirements.txt](requirements.txt)

</details>



This document provides a detailed overview of the core components that make up OpenFace, a face recognition system that uses deep neural networks. These components form the fundamental pipeline that processes images to produce face embeddings, which can then be used for various face recognition tasks.

For information about installing and setting up OpenFace, see [Installation and Setup](#2). For details on demo applications that utilize these core components, see [Demo Applications](#4).

## 1. Core Components Overview

OpenFace consists of three main core components that work together to provide face recognition functionality:

1. **Face Detection and Alignment (AlignDlib)**: Locates faces in images and normalizes their pose
2. **Neural Network Feature Extraction (TorchNeuralNet/OpenFaceNet)**: Generates feature vectors (embeddings) from aligned face images
3. **Face Classification and Comparison**: Utilizes the embeddings for recognition tasks

The following diagram illustrates the relationship between these core components and the overall data flow:

```mermaid
flowchart LR
    subgraph "Face Recognition Pipeline"
        direction LR
        A["Input Image"] --> B["AlignDlib"]
        B --> C["Aligned Face"]
        C --> D["TorchNeuralNet/OpenFaceNet"]
        D --> E["Face Embedding (128-d vector)"]
        E --> F1["Face Comparison"]
        E --> F2["Face Classification"]
    end

    subgraph "External Dependencies"
        G["dlib"] -.-> B
        H["PyTorch"] -.-> D
    end
```

Sources: [openface/__init__.py:1-11](), [README.md:40-53]()

## 2. Face Detection and Alignment (AlignDlib)

The face detection and alignment component is responsible for:
1. Detecting faces in images
2. Estimating facial landmarks (eyes, nose, mouth)
3. Aligning faces to a standard pose to ensure consistent input for the neural network

AlignDlib acts as a wrapper around dlib's face detection and facial landmark detection capabilities. It normalizes face images by performing an affine transformation that aligns the eyes and bottom lip to appear in consistent positions across all processed images.

```mermaid
flowchart TD
    A["Input Image"] --> B["Face Detection\n(dlib HOG detector)"]
    B --> C["Facial Landmark Detection\n(68 point predictor)"]
    C --> D["Affine Transformation"]
    D --> E["Aligned Face Image\n(96x96 pixels)"]
    
    subgraph "AlignDlib"
        B
        C
        D
    end
```

### Key Features of AlignDlib

- Supports multiple face detection methods: HOG-based (default) and CNN-based
- Performs facial landmark detection using dlib's pre-trained 68-point predictor
- Crops and aligns faces to a standardized size (96x96 pixels) for neural network input
- Supports configurable output dimensions and landmark locations

Sources: [openface/__init__.py:5](), [docs/index.md:84-94]()

## 3. Neural Network and Face Embeddings

The neural network component processes aligned face images to produce feature vectors called embeddings. These embeddings represent faces in a 128-dimensional space where:
- Similar faces are close together in the embedding space
- Different faces are far apart in the embedding space

OpenFace implements this functionality in two forms:
1. **TorchNeuralNet**: A wrapper that interfaces with the Torch-based neural network model
2. **OpenFaceNet**: A PyTorch implementation of the same network architecture

### Network Architecture

The neural network is based on Google's FaceNet paper and uses a modified Inception architecture with the following structure:

```mermaid
flowchart TD
    A["Aligned Face\n(96x96x3)"] --> B["Convolutional Layers\n(Conv + BatchNorm + ReLU)"]
    B --> C["Inception Modules\n(3a, 3b, 3c, 4a, 4e, 5a, 5b)"]
    C --> D["Average Pooling"]
    D --> E["Linear Layer\n(736 → 128)"]
    E --> F["L2 Normalization"]
    F --> G["Face Embedding\n(128-d unit vector)"]
    
    subgraph "OpenFaceNet"
        B
        C
        D
        E
        F
    end
```

### Key Points about the Neural Network

- Converts a 96x96 pixel face image into a 128-dimensional unit vector
- Uses a deep network architecture with multiple Inception modules
- The network was trained using triplet loss to ensure that:
  - Embeddings of the same person are close together
  - Embeddings of different people are far apart
- The embedding vectors are L2-normalized to lie on a unit hypersphere

Sources: [openface/__init__.py:6-7](), [openface/openfacenet.py:16-176]()

## 4. Face Classification and Comparison

The final core component involves using the generated face embeddings for recognition tasks:

### Face Comparison

Face comparison determines whether two face images belong to the same person by:
1. Generating embeddings for both faces
2. Computing the distance between the embeddings (usually Euclidean or cosine distance)
3. Applying a threshold to determine if they match

```mermaid
flowchart LR
    A1["Face Image 1"] --> B["Face\nEmbedding\nPipeline"]
    A2["Face Image 2"] --> B
    B --> C1["Embedding 1"]
    B --> C2["Embedding 2"]
    C1 --> D["Distance\nCalculation"]
    C2 --> D
    D --> E["Threshold\nComparison"]
    E --> F["Match/No Match"]
```

### Face Classification

Face classification identifies individuals from a database of known faces by:
1. Training a classifier (typically SVM) on labeled face embeddings
2. For a new face, generating its embedding
3. Using the classifier to determine the most likely identity

```mermaid
flowchart TD
    subgraph "Training Phase"
        A1["Labeled Face\nImages"] --> B1["Face\nEmbedding\nPipeline"]
        B1 --> C1["Labeled\nEmbeddings"]
        C1 --> D["Train SVM\nClassifier"]
        D --> E["Trained\nClassifier Model"]
    end
    
    subgraph "Recognition Phase"
        A2["Unknown Face"] --> B2["Face\nEmbedding\nPipeline"]
        B2 --> C2["Face Embedding"]
        C2 --> F["Classification\nwith SVM"]
        E -.-> F
        F --> G["Predicted Identity"]
    end
```

### Significance of Face Embeddings

The face embeddings provide several advantages for recognition tasks:
- Compact representation (128 dimensions vs. thousands of pixels)
- Meaningful distance metrics between faces
- Versatility for both comparison and classification tasks
- Robustness to variations in lighting, pose, and expression

Sources: [docs/index.md:95-107]()

## 5. Integration of Core Components

The following diagram shows how the core components integrate with each other and the broader OpenFace system:

```mermaid
graph TD
    subgraph "Core Components"
        A["AlignDlib"] --> B["Aligned Face"]
        B --> C["TorchNeuralNet/OpenFaceNet"]
        C --> D["Face Embedding"]
        D --> E1["Comparison"]
        D --> E2["Classification"]
    end
    
    subgraph "Applications"
        F1["compare.py"] --> A
        F1 --> C
        F1 --> E1
        
        F2["classifier.py"] --> A
        F2 --> C
        F2 --> E2
        
        F3["Web Demo"] --> A
        F3 --> C
        F3 --> E1
        F3 --> E2
    end
    
    subgraph "Training & Evaluation"
        G["Training Scripts"] -.-> |"Produces"| C
        D --> H["Evaluation Scripts"]
    end
```

### Dependencies

OpenFace's core components rely on several external libraries:

| Component | Key Dependencies |
|-----------|------------------|
| AlignDlib | dlib, OpenCV |
| TorchNeuralNet | Torch, torchfile |
| OpenFaceNet | PyTorch, torchvision |
| Classification | scikit-learn |
| General | numpy, scipy, pandas |

Sources: [requirements.txt:1-10](), [README.md:40-53]()

## Summary

The core components of OpenFace work together to transform raw face images into meaningful representations that enable accurate face recognition. The pipeline begins with face detection and alignment, proceeds through neural network feature extraction to generate embeddings, and concludes with methods for comparison and classification.

These components provide the foundation upon which all OpenFace applications and demos are built, enabling tasks such as face verification, identification, and clustering. The modular architecture allows for flexibility in deployment and usage, making OpenFace a powerful tool for face recognition tasks.

Sources: [openface/__init__.py:1-11](), [docs/index.md:78-108]()

---

# Page: Face Detection and Alignment

# Face Detection and Alignment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openface/align_dlib.py](openface/align_dlib.py)
- [setup.py](setup.py)
- [util/align-dlib.py](util/align-dlib.py)
- [util/detect-outliers.py](util/detect-outliers.py)
- [util/tsne.py](util/tsne.py)

</details>



This page details the face detection and alignment subsystem in OpenFace, which serves as the first crucial step in the face recognition pipeline. This component is responsible for locating faces in images and standardizing their position, orientation, and scale before they're fed into neural networks for feature extraction. For information about the neural network components that process the aligned faces, see [Neural Network and Face Embeddings](#3.2).

## 1. Overview

Face detection and alignment is implemented primarily through the `AlignDlib` class, which provides a wrapper around dlib's face detection and facial landmark prediction functionalities. This component ensures that faces are properly normalized so that facial features appear in consistent locations, which significantly improves the performance of subsequent face recognition steps.

```mermaid
flowchart TB
    A["Input Image"] --> B["Face Detection"]
    B --> C["Facial Landmark Detection"]
    C --> D["Geometric Transformation"]
    D --> E["Aligned Face"]
    
    subgraph "AlignDlib"
        B
        C
        D
    end
```

Sources: [openface/align_dlib.py:63-201]()

## 2. System Architecture

The face detection and alignment component consists of two main parts: face detection and face alignment. The face detection identifies faces in images, while the face alignment uses facial landmarks to standardize the face positions.

```mermaid
flowchart LR
    subgraph "Face Detection"
        A["dlib.get_frontal_face_detector()"] -->|"HOG-based"| B["Face Bounding Box"]
        C["dlib.cnn_face_detection_model_v1()"] -->|"CNN-based"| B
    end
    
    subgraph "Face Alignment"
        D["dlib.shape_predictor()"] --> E["Facial Landmarks"]
        E --> F["Affine Transformation"]
        F --> G["Aligned Face"]
    end
    
    B --> D
```

Sources: [openface/align_dlib.py:81-98](), [openface/align_dlib.py:141-156](), [openface/align_dlib.py:158-201]()

## 3. AlignDlib Class

The `AlignDlib` class is the primary interface for face detection and alignment in OpenFace. It wraps the dlib functionality and provides methods for finding faces and aligning them.

### 3.1 Initialization

The `AlignDlib` constructor takes the path to a face predictor model and optional parameters:

```python
def __init__(self, facePredictor, faceDetector=None, upsample=1):
```

- `facePredictor`: Path to dlib's face predictor model (required)
- `faceDetector`: Path to dlib's CNN face detector model (optional, uses HOG detector if not provided)
- `upsample`: Image upsampling factor for face detection (default: 1)

### 3.2 Key Methods

| Method | Description |
|--------|-------------|
| `getAllFaceBoundingBoxes(rgbImg)` | Finds all face bounding boxes in an image |
| `getLargestFaceBoundingBox(rgbImg, skipMulti=False)` | Finds the largest face bounding box in an image |
| `findLandmarks(rgbImg, bb)` | Finds facial landmarks for a given bounding box |
| `align(imgDim, rgbImg, bb=None, landmarks=None, landmarkIndices=INNER_EYES_AND_BOTTOM_LIP, skipMulti=False)` | Aligns a face to a standard position |

Sources: [openface/align_dlib.py:63-201]()

## 4. Face Detection

OpenFace supports two types of face detectors through dlib:

1. **HOG-based Detector**: Default detector, faster but less accurate for non-frontal faces
2. **CNN-based Detector**: More accurate but computationally intensive

The face detector returns one or more bounding boxes (rectangles) containing detected faces. 

```mermaid
flowchart TB
    A["Input RGB Image"] --> B{"detector_type == 'HOG'?"}
    B -->|"Yes"| C["self.detector(rgbImg, upsample)"]
    B -->|"No"| D["self.detector(rgbImg, upsample)"]
    C --> E["dlib.rectangles (Face Bounding Boxes)"]
    D --> F["Filter CNN results by confidence"]
    F --> E
```

Sources: [openface/align_dlib.py:100-120]()

## 5. Facial Landmarks

After detecting a face, the system finds 68 facial landmarks using dlib's shape predictor. These landmarks identify key facial features such as eyes, nose, mouth, and jawline.

```mermaid
flowchart LR
    A["Face Bounding Box"] --> B["dlib.shape_predictor()"]
    B --> C["68 Facial Landmarks"]
    
    subgraph "Landmark Sets"
        D["INNER_EYES_AND_BOTTOM_LIP = [39, 42, 57]"]
        E["OUTER_EYES_AND_NOSE = [36, 45, 33]"]
    end
```

The predefined landmark index sets are used to specify which landmarks to use for alignment:

- `INNER_EYES_AND_BOTTOM_LIP`: Uses the inner corners of the eyes and the bottom of the lip [39, 42, 57]
- `OUTER_EYES_AND_NOSE`: Uses the outer corners of the eyes and the nose [36, 45, 33]

Sources: [openface/align_dlib.py:77-79](), [openface/align_dlib.py:141-156]()

## 6. Face Alignment Process

The alignment process transforms a detected face to a standardized position and size:

```mermaid
flowchart TB
    A["Input Image & Bounding Box"] --> B["Find Facial Landmarks"]
    B --> C["Select Specific Landmarks for Alignment"]
    C --> D["Calculate Affine Transformation"]
    D --> E["Apply Transformation"]
    E --> F["Aligned Face Image"]
```

The alignment uses an affine transformation to map the selected facial landmarks to predetermined positions defined in the `TEMPLATE` constant. This ensures that facial features like eyes and nose appear in the same position across all images, regardless of the original head pose.

The process:
1. Detect a face in the image
2. Find all 68 facial landmarks
3. Select a subset of landmarks (e.g., INNER_EYES_AND_BOTTOM_LIP)
4. Calculate an affine transformation to map these landmarks to the template
5. Apply the transformation to the image
6. Crop to the specified dimensions (usually 96x96 pixels)

Sources: [openface/align_dlib.py:158-201](), [openface/align_dlib.py:22-56]()

## 7. Template and Normalized Coordinates

The alignment template defines the target positions for facial landmarks in the normalized coordinate space. It's defined as a set of 68 points that represent the ideal positions of facial landmarks after alignment.

```mermaid
flowchart TB
    A["TEMPLATE (68 normalized coordinates)"] --> B["Scale to imgDim"]
    C["Input Facial Landmarks"] --> D["Affine Transformation Matrix"]
    B --> D
    D --> E["Transform Image"]
```

The template is defined in normalized coordinates in [openface/align_dlib.py:22-56]() and scaled to the target image dimensions during alignment.

Sources: [openface/align_dlib.py:22-56](), [openface/align_dlib.py:197-199]()

## 8. Usage in the OpenFace Pipeline

The face detection and alignment component fits into the larger OpenFace pipeline as the first step before feature extraction:

```mermaid
flowchart LR
    A["Input Image"] --> B["AlignDlib.getLargestFaceBoundingBox()"]
    B --> C["AlignDlib.align()"]
    C --> D["Aligned Face Image"]
    D --> E["Neural Network Feature Extraction"]
    E --> F["Face Embedding Vector"]
```

Common usage pattern:

1. Create an `AlignDlib` instance with a face predictor model
2. Detect faces in an image
3. Align the detected face(s)
4. Pass the aligned face to the neural network for feature extraction

Sources: [util/align-dlib.py:79-139]()

## 9. Command-line Utilities

OpenFace provides a command-line utility, `align-dlib.py`, for batch processing images:

```bash
./align-dlib.py align [landmarks] [inputDir] [outputDir] --size [imgDim]
```

This utility aligns all faces in an input directory and saves the aligned faces to an output directory.

The utility supports two modes:
- `computeMean`: Compute the mean of facial landmarks from a set of images
- `align`: Align faces in a directory of images

Sources: [util/align-dlib.py:79-139](), [util/align-dlib.py:140-174]()

## 10. Integration with Other Components

The face detection and alignment component is a prerequisite for other OpenFace components:

| Component | Interaction |
|-----------|-------------|
| Neural Network | Receives aligned face images as input |
| Batch Processing | Uses alignment for preprocessing datasets |
| Web Demo | Uses real-time detection and alignment |
| Classification | Requires aligned faces for consistent results |

Sources: [util/align-dlib.py:1-174](), [util/detect-outliers.py:1-86]()

## 11. Performance Considerations

When using the face detection and alignment subsystem, consider:

1. HOG detector is faster but less accurate for non-frontal faces
2. CNN detector is more accurate but computationally intensive
3. The upsample parameter can improve detection of smaller faces but increases computation time
4. Alignment is deterministic and relatively fast once faces are detected

For high-performance applications, consider preprocessing images in batch mode rather than aligning them in real-time.

Sources: [openface/align_dlib.py:81-98](), [openface/align_dlib.py:100-120]()

## 12. Implementation Example

Here's a simplified example of how to use the `AlignDlib` class:

```python
import openface

# Initialize the face alignment tool
align = openface.AlignDlib('models/dlib/shape_predictor_68_face_landmarks.dat')

# Load an image
img = cv2.imread('image.jpg')
rgb_img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

# Detect a face
bb = align.getLargestFaceBoundingBox(rgb_img)

# Align the face
aligned_face = align.align(96, rgb_img, bb, landmarkIndices=align.OUTER_EYES_AND_NOSE)
```

Sources: [util/align-dlib.py:96-135]()

---

# Page: Neural Network and Face Embeddings

# Neural Network and Face Embeddings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/openface/nn2.def.lua](models/openface/nn2.def.lua)
- [models/openface/nn4.def.lua](models/openface/nn4.def.lua)
- [models/openface/nn4.small1.def.lua](models/openface/nn4.small1.def.lua)
- [models/openface/nn4.small2.def.lua](models/openface/nn4.small2.def.lua)
- [openface/data.py](openface/data.py)
- [openface/helper.py](openface/helper.py)
- [openface/torch_neural_net.lutorpy.py](openface/torch_neural_net.lutorpy.py)
- [openface/torch_neural_net.py](openface/torch_neural_net.py)

</details>



This page documents the neural network architecture and face embedding generation components of OpenFace. It explains how aligned face images are converted into compact, numerical representations (embeddings) that can be used for face verification, recognition, and clustering tasks. For information about face detection and alignment that precedes this step, see [Face Detection and Alignment](#3.1).

## Overview of Face Embeddings

Face embeddings are fixed-length vector representations of faces that capture facial features in a way that similar faces have similar embeddings. OpenFace uses deep convolutional neural networks based on the FaceNet architecture to generate these embeddings.

```mermaid
flowchart LR
    A["Aligned Face Image"] --> B["Neural Network"]
    B --> C["Face Embedding Vector"]
    C --> D["Face Comparison"]
    C --> E["Face Classification"]
    C --> F["Face Clustering"]
    
    subgraph "OpenFace Core Components"
        B
    end
```

Sources: [openface/torch_neural_net.py:34-110](), [models/openface/nn4.def.lua:1-179]()

Key characteristics of OpenFace's face embeddings:
- 128-dimensional vector (by default)
- Normalized to have unit length (L2 norm = 1)
- Generated by a deep neural network
- Distance between embeddings corresponds to face similarity

## Neural Network Architecture

OpenFace provides several pre-trained neural network models, each with different architectures and trade-offs between accuracy and computational requirements.

### Network Models

OpenFace includes the following pre-trained models:

| Model | Input Size | Parameters | Description |
|-------|------------|------------|-------------|
| nn4.small2.v1 | 96×96 | 3,733,968 | Default model with best size/accuracy tradeoff |
| nn4.small1 | 96×96 | 5,579,520 | NN4 with 4c and 4d layers removed |
| nn4 | 96×96 | 6,959,088 | Full implementation of FaceNet's NN4 |
| nn2 | 224×224 | 7,472,144 | Implementation of FaceNet's NN2 |

Sources: [models/openface/nn4.small2.def.lua:1-148](), [models/openface/nn4.small1.def.lua:1-158](), [models/openface/nn4.def.lua:1-179](), [models/openface/nn2.def.lua:1-179]()

### Network Architecture Diagram

The networks are based on the Google Inception architecture with specialized modifications for face recognition:

```mermaid
flowchart TD
    Input["Input Image (3×96×96)"] --> Conv1["Conv (7×7, stride 2)"]
    Conv1 --> BN1["Batch Normalization"]
    BN1 --> ReLU1["ReLU"]
    ReLU1 --> MaxPool1["Max Pooling"]
    MaxPool1 --> LRN["Cross Map LRN"]
    
    LRN --> Conv2_1["Conv (1×1)"]
    Conv2_1 --> BN2_1["Batch Normalization"]
    BN2_1 --> ReLU2_1["ReLU"]
    ReLU2_1 --> Conv2_2["Conv (3×3)"]
    Conv2_2 --> BN2_2["Batch Normalization"]
    BN2_2 --> ReLU2_2["ReLU"]
    ReLU2_2 --> LRN2["Cross Map LRN"]
    LRN2 --> MaxPool2["Max Pooling"]
    
    MaxPool2 --> Inc3a["Inception (3a)"]
    Inc3a --> Inc3b["Inception (3b)"]
    Inc3b --> Inc3c["Inception (3c)"]
    Inc3c --> Inc4a["Inception (4a)"]
    
    subgraph "Small2 Model Removes These"
        Inc4b["Inception (4b)"]
        Inc4c["Inception (4c)"]
        Inc4d["Inception (4d)"]
    end
    
    Inc4a --> Inc4e["Inception (4e)"]
    Inc4e --> Inc5a["Inception (5a)"]
    Inc5a --> Inc5b["Inception (5b)"]
    Inc5b --> AvgPool["Average Pooling"]
    AvgPool --> Linear["Linear Layer"]
    Linear --> Normalize["L2 Normalization"]
    Normalize --> Output["Output Embedding (128-d)"]
```

Sources: [models/openface/nn4.small2.def.lua:28-147](), [models/openface/nn4.def.lua:27-178]()

### Inception Modules

The neural networks use Inception modules, which process the input with multiple filters of different sizes in parallel and concatenate the results:

```mermaid
flowchart LR
    Input["Input Feature Map"] --> Conv1x1_1["1×1 Conv"]
    Input --> Conv1x1_2["1×1 Conv"]
    Input --> Conv1x1_3["1×1 Conv"]
    Input --> Pool["Pooling"]
    
    Conv1x1_2 --> Conv3x3["3×3 Conv"]
    Conv1x1_3 --> Conv5x5["5×5 Conv"]
    Pool --> Conv1x1_4["1×1 Conv"]
    
    Conv1x1_1 --> Concat["Concatenate"]
    Conv3x3 --> Concat
    Conv5x5 --> Concat
    Conv1x1_4 --> Concat
    
    Concat --> Output["Output Feature Map"]
```

Sources: [models/openface/nn4.def.lua:60-167](), [models/openface/nn4.small2.def.lua:61-136]()

## Face Embedding Generation

### Processing Pipeline

The process of generating face embeddings involves:

```mermaid
sequenceDiagram
    participant User as "Python Application"
    participant TNN as "TorchNeuralNet"
    participant Lua as "Lua Subprocess"
    participant NN as "Neural Network Model"
    
    User->>TNN: forward(rgbImg) or forwardPath(imgPath)
    TNN->>Lua: Write image path to stdin
    Lua->>NN: Process image through network
    NN->>Lua: Return embedding vector
    Lua->>TNN: Write embedding to stdout
    TNN->>User: Return numpy array embedding
```

Sources: [openface/torch_neural_net.py:112-206]()

### Code Implementation

The primary interface for generating face embeddings is the `TorchNeuralNet` class:

```python
# Example usage
import openface

# Create neural network object
net = openface.TorchNeuralNet(model='/path/to/model.t7', imgDim=96, cuda=False)

# Generate embedding from an image file
embedding = net.forwardPath('/path/to/aligned/face.jpg')

# Generate embedding from an RGB image in memory
embedding = net.forward(rgbImg)
```

The class maintains a Lua subprocess running the Torch model and communicates with it to process images. There's also an alternative implementation using lutorpy that directly interfaces with Torch in the same process.

Sources: [openface/torch_neural_net.py:34-206](), [openface/torch_neural_net.lutorpy.py:39-114]()

## Embedding Properties and Applications

### Embedding Vector Characteristics

The face embeddings have several key properties:

1. **Fixed Dimension**: Typically 128-dimensional, configurable during training
2. **Unit Length**: Normalized to have L2 norm = 1
3. **Euclidean Distance**: Similarity between faces can be measured using Euclidean distance
4. **Angular Distance**: Alternatively, cosine similarity can be used

### Face Comparison Using Embeddings

To compare two faces:

```mermaid
flowchart LR
    A["Face 1 Image"] --> C["TorchNeuralNet"]
    B["Face 2 Image"] --> C
    C --> D["Embedding 1"]
    C --> E["Embedding 2"]
    D --> F["Calculate Distance"]
    E --> F
    F --> G["Compare with Threshold"]
    G --> H{"Same Person?"}
```

Sources: [openface/torch_neural_net.py:189-206]()

### Training with Triplet Loss

The neural networks are trained using triplet loss, where:
- An anchor face
- A positive face (same person as anchor)
- A negative face (different person than anchor)

are processed to optimize the network so that:
- Distance between anchor and positive is minimized
- Distance between anchor and negative is maximized

This ensures that embeddings of the same person's faces are close together, while embeddings of different people's faces are far apart.

## Advanced Technical Details

### Model Implementation Details

The neural network models are implemented in Lua using the Torch framework. Key components include:

- **Spatial Convolutions**: Process the 2D image data
- **Batch Normalization**: Stabilizes and accelerates training
- **ReLU Activations**: Introduce non-linearity
- **Inception Modules**: Parallel convolution paths with different filter sizes
- **Pooling Layers**: Reduce spatial dimensions
- **Final L2 Normalization**: Ensures unit length embeddings

Sources: [models/openface/nn4.small2.def.lua:28-147](), [models/openface/nn4.def.lua:27-178]()

### Technical Considerations

When using the neural network component:

1. **Memory Usage**: The models require significant memory, especially with CUDA enabled
2. **Processing Time**: Forward passes typically take 5-20ms on a GPU, 50-200ms on CPU
3. **Input Requirements**: Images must be aligned properly (see [Face Detection and Alignment](#3.1))
4. **Batch Processing**: For efficiency, multiple images can be processed in batches

Sources: [openface/torch_neural_net.py:57-89]()

---

# Page: Face Classification and Comparison

# Face Classification and Comparison

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demos/classifier.py](demos/classifier.py)
- [demos/compare.py](demos/compare.py)

</details>



## Purpose and Scope

This document describes the face classification and comparison subsystems in OpenFace. These subsystems utilize face embeddings (generated by the neural network described in [Neural Network and Face Embeddings](#3.2)) to perform identity verification and recognition tasks. Specifically, this page covers:

- How face embeddings are used for comparison between faces
- How face classifications systems are trained and used for identity recognition
- Implementation details of the comparison and classification algorithms

## Core Concepts

```mermaid
flowchart TD
    A["Face Image"] --> B["Neural Network"]
    B --> C["Face Embedding Vector (128D)"]
    
    C --> D["Face Comparison"]
    C --> E["Face Classification"]
    
    D --> F["Similarity Score"]
    E --> G["Identity Label"]
    
    subgraph "Classification Methods"
        E --> H["SVM Classifier"]
        E --> I["GMM Classifier"]
        E --> J["Other ML Models"]
    end
    
    subgraph "Comparison Method"
        D --> K["L2 Distance"]
    end
```

**Diagram: Face Classification and Comparison Overview**

Sources: [demos/classifier.py](), [demos/compare.py]()

Face classification and comparison are two distinct but related tasks in face recognition:

1. **Face Comparison**: Directly comparing two face embeddings to determine if they represent the same person
2. **Face Classification**: Identifying a face by classifying its embedding into one of several known identities

Both approaches rely on the 128-dimensional face embeddings produced by OpenFace's neural network.

## Face Comparison

Face comparison in OpenFace is a straightforward process that measures the similarity between two face embeddings using the L2 (Euclidean) distance.

```mermaid
sequenceDiagram
    participant User
    participant compare.py as "compare.py"
    participant openface as "openface.TorchNeuralNet"
    participant AlignDlib as "openface.AlignDlib"
    
    User->>compare.py: Provide two image paths
    
    loop For each image
        compare.py->>AlignDlib: getLargestFaceBoundingBox()
        AlignDlib-->>compare.py: Bounding box
        compare.py->>AlignDlib: align()
        AlignDlib-->>compare.py: Aligned face
        compare.py->>openface: forward()
        openface-->>compare.py: Face embedding
    end
    
    compare.py->>compare.py: Calculate L2 distance
    compare.py-->>User: Similarity score
```

**Diagram: Face Comparison Process Flow**

Sources: [demos/compare.py:65-104]()

### How It Works

1. For each input image, a face is detected, aligned, and processed through the neural network to obtain a 128-dimensional face embedding
2. The difference vector between the two embeddings is calculated
3. The squared L2 distance (dot product of the difference vector with itself) is computed
4. Lower distances indicate higher similarity, suggesting the faces belong to the same person

The implementation in `compare.py` calculates this as:

```python
d = getRep(img1) - getRep(img2)
squared_distance = np.dot(d, d)
```

### Interpreting Comparison Results

Typically:
- Distance < 0.6: Same person (high confidence)
- Distance 0.6-0.8: Same person (medium confidence)
- Distance > 0.8: Different people

These thresholds may need adjustment based on your specific application and requirements.

Sources: [demos/compare.py:100-104]()

## Face Classification

Unlike comparison, classification requires training a machine learning model on a set of face embeddings with known identities. Once trained, this model can predict the identity of a new face embedding.

```mermaid
flowchart LR
    subgraph "Training Phase"
        A["Input Images"] --> B["Face Detection & Alignment"]
        B --> C["Feature Extraction (NN)"]
        C --> D["Face Embeddings"]
        D --> E["Training Classifier"]
        E --> F["Trained Model"]
    end
    
    subgraph "Inference Phase"
        G["New Face"] --> H["Face Detection & Alignment"]
        H --> I["Feature Extraction (NN)"]
        I --> J["Face Embedding"]
        J --> K["Classifier Prediction"]
        F -.-o K
        K --> L["Identity + Confidence"]
    end
```

**Diagram: Face Classification Pipeline**

Sources: [demos/classifier.py:103-171](), [demos/classifier.py:174-203]()

### Supported Classifiers

OpenFace supports several machine learning algorithms for classification:

| Classifier | Description | Use Case |
|------------|-------------|----------|
| LinearSVM | Linear Support Vector Machine | Default, good balance of speed and accuracy |
| RadialSVM | SVM with RBF kernel | Better for non-linear data separation |
| GridSearchSVM | SVM with hyperparameter tuning | When optimizing for accuracy |
| GMM | Gaussian Mixture Model | When modeling complex distributions |
| DecisionTree | Decision Tree Classifier | Interpretable models |
| GaussianNB | Naive Bayes Classifier | Fast training and simple |
| DBN | Deep Belief Network | Complex pattern recognition |

Source: [demos/classifier.py:117-159]()

### Training a Classifier

The training process in OpenFace involves:

1. Loading pre-computed face embeddings and their labels from CSV files
2. Encoding the labels into numeric format
3. Training the selected classifier on the embeddings data
4. Saving the trained classifier and label encoder as a pickle file

```mermaid
sequenceDiagram
    participant User
    participant classifier.py as "classifier.py train"
    participant sklearn as "scikit-learn"
    
    User->>classifier.py: Run with training data
    classifier.py->>classifier.py: Load embeddings from reps.csv
    classifier.py->>classifier.py: Load labels from labels.csv
    classifier.py->>sklearn: Initialize chosen classifier
    
    alt LDA dimensionality reduction
        classifier.py->>sklearn: Create Pipeline with LDA
    end
    
    classifier.py->>sklearn: fit(embeddings, labels)
    classifier.py->>classifier.py: Save classifier.pkl
    classifier.py-->>User: Trained model
```

**Diagram: Classifier Training Workflow**

Sources: [demos/classifier.py:103-171]()

### Inference with a Trained Classifier

Once trained, the classifier can be used to identify faces:

1. Load the trained classifier and label encoder
2. For each input image:
   - Detect and align the face
   - Generate the face embedding
   - Use the classifier to predict the identity
   - Get the confidence score for the prediction

```mermaid
sequenceDiagram
    participant User
    participant classifier.py as "classifier.py infer"
    participant model as "classifier.pkl"
    participant openface as "openface modules"
    
    User->>classifier.py: Run with image path
    classifier.py->>model: Load classifier and label encoder
    
    loop For each image
        classifier.py->>openface: Get face representation
        openface-->>classifier.py: Face embedding
        classifier.py->>model: predict_proba(embedding)
        model-->>classifier.py: Probability for each identity
        classifier.py->>classifier.py: Find highest probability
        classifier.py-->>User: Predicted identity and confidence
    end
```

**Diagram: Inference Process Flow**

Sources: [demos/classifier.py:174-203]()

## Implementation Details

### Key Functions and Components

The face comparison and classification functionality is implemented primarily in two demo scripts:

1. **compare.py** - For direct comparison between faces
   - `getRep(imgPath)`: Generates the face embedding for an image
   - Main loop: Computes distances between all pairs of provided images

2. **classifier.py** - For training and using classifiers
   - `getRep(imgPath, multiple)`: Generates face embeddings, optionally for multiple faces
   - `train(args)`: Trains a classifier on pre-computed embeddings
   - `infer(args, multiple)`: Uses a trained classifier to identify faces in images

Both scripts rely on the core OpenFace modules:
- `openface.AlignDlib`: For face detection and alignment
- `openface.TorchNeuralNet`: For generating face embeddings

Sources: [demos/compare.py:65-98](), [demos/classifier.py:54-100](), [demos/classifier.py:103-171](), [demos/classifier.py:174-203]()

### Workflow Breakdown

```mermaid
graph TD
    subgraph "Face Comparison"
        A1["Input Images"] --> B1["Face Detection"]
        B1 --> C1["Face Alignment"]
        C1 --> D1["Feature Extraction"]
        D1 --> E1["L2 Distance Calculation"]
        E1 --> F1["Similarity Score"]
    end
    
    subgraph "Face Classification - Training"
        A2["Aligned Images Dataset"] --> B2["Extract Features for All"]
        B2 --> C2["Save as reps.csv & labels.csv"]
        C2 --> D2["Train ML Classifier"]
        D2 --> E2["Save classifier.pkl"]
    end
    
    subgraph "Face Classification - Inference"
        A3["New Image"] --> B3["Face Detection"]
        B3 --> C3["Face Alignment"]
        C3 --> D3["Feature Extraction"]
        D3 --> E3["Classifier Prediction"]
        E2 -.-> E3
        E3 --> F3["Identity + Confidence"]
    end
```

**Diagram: Complete Workflow for Face Comparison and Classification**

Sources: [demos/compare.py](), [demos/classifier.py]()

## Advanced Usage

### Multiple Face Classification

OpenFace supports detecting and classifying multiple faces in a single image:

```bash
./classifier.py infer classifier.pkl image.jpg --multi
```

This will:
1. Detect all faces in the image
2. Sort them from left to right
3. Classify each face individually
4. Report the identity and confidence for each

Sources: [demos/classifier.py:184-198]()

### Using Dimensionality Reduction

For improved classification performance, OpenFace supports Linear Discriminant Analysis (LDA) for dimensionality reduction:

```bash
./classifier.py train --ldaDim 50 /path/to/data
```

This reduces the 128-dimensional face embeddings to a lower-dimensional space that maximizes class separability.

Sources: [demos/classifier.py:161-164]()

### Classifier Selection

Different classifiers have different strengths:

- **LinearSVM**: Good default choice (fast training, good accuracy)
- **RadialSVM**: Better for complex, non-linear relationships
- **GMM**: Provides distance from class means for confidence estimation
- **GridSearchSVM**: Best performance but significantly slower training

To specify a classifier during training:

```bash
./classifier.py train --classifier RadialSvm /path/to/data
```

Sources: [demos/classifier.py:117-159](), [demos/classifier.py:232-245]()

## Summary

The face classification and comparison subsystems in OpenFace provide flexible methods for face recognition tasks. By leveraging the high-quality face embeddings from the neural network, these subsystems enable accurate face verification (comparing two faces) and identification (recognizing a face from a known set).

Choosing between comparison and classification depends on your use case:
- For simple verification ("Are these two faces the same person?"), use direct comparison
- For identification among many individuals, train a classifier

Both approaches are implemented in OpenFace with convenient command-line interfaces and can be easily integrated into larger applications.

---

# Page: Demo Applications

# Demo Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demos/classifier.py](demos/classifier.py)
- [demos/compare.py](demos/compare.py)
- [docs/index.md](docs/index.md)
- [docs/release-notes.md](docs/release-notes.md)

</details>



## Purpose and Scope

This document provides an overview of the demo applications included with OpenFace. These applications demonstrate how to use OpenFace's core components for various face recognition tasks, from simple face comparison to real-time face recognition. For information about the core components themselves, see [Core Components](#3).

## Overview of Demo Applications

OpenFace includes several demo applications that showcase the system's capabilities:

```mermaid
flowchart LR
    subgraph "Demo Applications"
        A["compare.py"] --> E["Face Comparison"]
        B["classifier.py"] --> F["Face Classification"]
        C["classifier_webcam.py"] --> G["Real-time Classification"]
        D["Web Demo"] --> H["Interactive Browser-based Demo"]
        I["vis-outputs.lua"] --> J["Neural Network Visualization"]
    end

    subgraph "Core OpenFace Components"
        K["AlignDlib"] -.-> A & B & C & D
        L["TorchNeuralNet"] -.-> A & B & C & D & I
        M["Face Embedding Vectors"] -.-> A & B & C & D
    end
```

Sources: [README.md:40-48]()

## Command-Line Demo Applications

### Face Comparison (compare.py)

The compare.py demo allows users to calculate the similarity between faces in different images. It processes each input image, finds the largest face, aligns it, and computes a 128-dimensional face embedding. It then computes the squared L2 distance between these embeddings, which serves as a measure of face similarity.

```mermaid
sequenceDiagram
    participant "User" as U
    participant "compare.py" as C
    participant "AlignDlib" as A
    participant "TorchNeuralNet" as T
    
    U->>C: Execute with image paths
    
    loop For each image
        C->>A: getLargestFaceBoundingBox(rgbImg)
        A-->>C: Return bounding box
        C->>A: align(imgDim, rgbImg, bb)
        A-->>C: Return aligned face
        C->>T: forward(alignedFace)
        T-->>C: Return face embedding vector
    end
    
    loop For each image pair
        C->>C: Calculate distance between embeddings
        C-->>U: Display squared L2 distance
    end
```

Usage example:
```
./demos/compare.py images/person1.jpg images/person2.jpg
```

This demo represents the simplest use case of OpenFace - determining if two images contain the same person based on face similarity.

Sources: [demos/compare.py:25-104]()

### Face Classification (classifier.py)

The classifier.py demo demonstrates how to train and use face recognition classifiers. It has two modes of operation:

1. **Training Mode**: Trains a classifier on pre-processed face embeddings
2. **Inference Mode**: Uses a trained classifier to identify faces in new images

```mermaid
flowchart TD
    subgraph "Training Mode"
        A["Load face embeddings\nand labels"] --> B["Train classifier"]
        B --> C["Save classifier model"]
    end
    
    subgraph "Inference Mode"
        D["Load classifier model"] --> E["Load image"]
        E --> F["Detect and align face"]
        F --> G["Generate face embedding"]
        G --> H["Classify face"]
        H --> I["Output identity and confidence"]
    end
    
    J["Pre-processed embeddings\nand labels"] -.-> A
    K["AlignDlib"] -.-> F
    L["TorchNeuralNet"] -.-> G
```

The classifier supports several classification methods:
- LinearSVM (default)
- RadialSVM (RBF kernel)
- GridSearchSVM
- GMM (Gaussian Mixture Model)
- DecisionTree
- GaussianNB (Naive Bayes)
- DBN (Deep Belief Network)

Usage examples:
```
# Training
./demos/classifier.py train ./generated-embeddings/

# Classification (inference)
./demos/classifier.py infer ./generated-embeddings/classifier.pkl ./test-images/person1.jpg
```

Sources: [demos/classifier.py:103-169](), [demos/classifier.py:174-203]()

### Webcam Classification (classifier_webcam.py)

This demo extends classifier.py to perform real-time face recognition using a webcam feed. It loads a pre-trained classifier model and processes video frames to identify people in real-time.

```mermaid
flowchart TD
    A["Webcam"] --> B["Capture frame"]
    B --> C["Detect faces"]
    C --> D["Align faces"]
    D --> E["Generate embeddings"]
    E --> F["Classify identities"]
    F --> G["Display results"]
    G --> B
    
    H["Pre-trained\nclassifier model"] -.-> F
```

This demo is useful for interactive applications that require real-time face recognition.

Sources: [README.md:48]()

### Neural Network Visualization (vis-outputs.lua)

The vis-outputs.lua demo allows users to visualize the internal outputs of the neural network. This helps in understanding how the network processes face images and generates embeddings.

Sources: [README.md:45-46]()

## Web Demo

The web demo provides a browser-based interface for real-time face recognition. It uses a webcam to capture video, processes the frames with OpenFace, and displays recognition results in the browser.

```mermaid
flowchart TD
    A["Browser"] --> B["Webcam Access"]
    B --> C["Video Stream"]
    C --> D["Server-side Processing"]
    
    subgraph "Server-side Processing"
        E["Face Detection"] --> F["Face Alignment"]
        F --> G["Face Embedding"]
        G --> H["Face Classification"]
    end
    
    H --> I["Recognition Results"]
    I --> A
    
    J["AlignDlib"] -.-> F
    K["TorchNeuralNet"] -.-> G
    L["Classifier"] -.-> H
```

The web demo is particularly useful for demonstrating OpenFace's capabilities in an interactive and visual manner, without requiring users to run command-line tools.

Sources: [README.md:43]()

## Batch Face Representation (batch-represent)

In addition to the interactive demos, OpenFace includes a utility for batch processing face images to generate embeddings:

```mermaid
flowchart LR
    A["Directory of\nAligned Face Images"] --> B["batch-represent"]
    B --> C["Embeddings CSV"]
    B --> D["Labels CSV"]
    
    E["TorchNeuralNet"] -.-> B
    
    C --> F["Train Classifier"]
    D --> F
    F --> G["classifier.pkl"]
```

This tool is essential for preparing data to train custom face recognition models. It processes a directory of aligned face images and outputs CSV files containing the face embeddings and corresponding labels.

Sources: [README.md:41-42]()

## Integration with Core Components

The demo applications showcase how the core components of OpenFace can be integrated to build face recognition systems:

```mermaid
flowchart TD
    subgraph "Input Processing"
        A["Image/Video Input"] --> B["Face Detection"]
        B --> C["Face Alignment"]
    end
    
    subgraph "Feature Extraction"
        C --> D["Neural Network"]
        D --> E["Face Embedding Vector"]
    end
    
    subgraph "Applications"
        E --> F["Face Comparison"]
        E --> G["Face Classification"]
        E --> H["Clustering"]
    end
    
    I["dlib"] -.-> B
    J["AlignDlib"] -.-> C
    K["TorchNeuralNet"] -.-> D
    
    L["compare.py"] -.-> F
    M["classifier.py"] -.-> G
```

Each demo application follows this general pipeline but adapts it for specific use cases:

| Demo | Input | Processing | Output | Use Case |
|------|-------|------------|--------|----------|
| compare.py | Two or more images | Detection, alignment, embedding | Similarity distance | Verify if faces belong to the same person |
| classifier.py (train) | Directory of embeddings | Machine learning training | Classifier model | Create a face recognition model |
| classifier.py (infer) | Images | Detection, alignment, embedding, classification | Identity prediction | Identify people in photos |
| classifier_webcam.py | Webcam video | Real-time processing | Identity predictions | Real-time face recognition |
| Web Demo | Browser webcam | Server-side processing | Interactive display | Demonstration and testing |

Sources: [demos/compare.py:65-98](), [demos/classifier.py:54-100]()

## Example Usage Workflow

A typical workflow using these demo applications might be:

1. Use `batch-represent` to generate embeddings for a set of labeled face images
2. Use `classifier.py train` to train a classifier on these embeddings
3. Use `classifier.py infer` or `classifier_webcam.py` to recognize faces in new images or video
4. Use the web demo to demonstrate the system to stakeholders

This workflow allows users to create custom face recognition systems with minimal coding effort.

Sources: [README.md:41-48]()

---

# Page: Web Demo

# Web Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demos/web/bower.json](demos/web/bower.json)
- [demos/web/css/main.css](demos/web/css/main.css)
- [demos/web/examples.md](demos/web/examples.md)
- [demos/web/favicon.ico](demos/web/favicon.ico)
- [demos/web/images/FacerecWebDemo.ai](demos/web/images/FacerecWebDemo.ai)
- [demos/web/index.html](demos/web/index.html)
- [demos/web/js/openface-demo.js](demos/web/js/openface-demo.js)
- [demos/web/simpleSSLServer.py](demos/web/simpleSSLServer.py)
- [demos/web/start-servers.sh](demos/web/start-servers.sh)
- [demos/web/update-vendor-deps.sh](demos/web/update-vendor-deps.sh)
- [demos/web/websocket-server.py](demos/web/websocket-server.py)

</details>



The Web Demo is a browser-based interface for real-time face recognition using OpenFace. It allows users to interact with OpenFace's facial recognition capabilities through a webcam, enabling face detection, alignment, recognition, and identity management. This page documents the architecture, functionality, and usage of the web demo component.

## 1. Overview

The OpenFace Web Demo provides a real-time interface that:
- Captures video from a user's webcam
- Detects and recognizes faces in the video stream
- Allows users to train the system by adding identities to faces
- Visualizes the recognition results and face representations
- Provides a simple interface for managing identities

The demo consists of a browser-based frontend that communicates with a Python WebSocket server backend. The backend performs the actual face recognition using OpenFace's core components.

### System Architecture Diagram

```mermaid
graph TD
    subgraph "Frontend (Browser)"
        UI["HTML/CSS UI"]
        JS["openface-demo.js"]
        Video["Webcam Input"]
    end
    
    subgraph "Backend (Python WebSocket Server)"
        WS["OpenFaceServerProtocol"]
        FD["Face Detection (AlignDlib)"]
        FE["Feature Extraction (TorchNeuralNet)"]
        SVM["SVM Classifier"]
        TSNE["t-SNE Visualization"]
    end
    
    Video -->|"Video Frames"| JS
    JS -->|"WebSocket Messages"| WS
    WS -->|"Response Messages"| JS
    WS --> FD
    FD --> FE
    FE --> SVM
    FE --> TSNE
    JS --> UI
```

Sources: [demos/web/index.html](), [demos/web/js/openface-demo.js](), [demos/web/websocket-server.py]()

## 2. Setup and Deployment

The Web Demo requires both an HTTPS server (to serve the web interface) and a WebSocket server (to process face recognition requests).

### Starting the Servers

The demo includes a shell script `start-servers.sh` that launches both servers:

```mermaid
graph LR
    Start["start-servers.sh"] --> HTTP["simpleSSLServer.py (HTTPS)"]
    Start --> WS["websocket-server.py (WebSocket)"]
    HTTP -->|"Port 8000"| UI["Web Interface"]
    WS -->|"Port 9000"| Backend["Face Recognition"]
```

By default, the HTTPS server runs on port 8000 and the WebSocket server on port 9000. These can be configured when running the start script:

```
./start-servers.sh [HTTP_PORT] [WEBSOCKET_PORT]
```

The server requires TLS certificates located in the `tls` directory.

Sources: [demos/web/start-servers.py](), [demos/web/simpleSSLServer.py]()

## 3. Frontend Components

The frontend consists of HTML, CSS, and JavaScript that provide the user interface and handle communication with the backend server.

### 3.1 User Interface

The UI is divided into several key sections:

1. **Video Display Area**: Shows either the raw webcam feed or annotated faces
2. **People in Video**: Displays identities of people currently detected in the video
3. **Server Connection**: Shows connection status and server selection
4. **Training Controls**: Toggle for training mode and person management
5. **Identity Management**: Table of face images and their assigned identities

```mermaid
graph TD
    UI["Web Interface"] --> VideoArea["Video Display Area"]
    UI --> PeopleSection["People in Video Section"]
    UI --> ServerSection["Server Connection"]
    UI --> TrainingSection["Training Controls"]
    UI --> IdentitySection["Identity Management"]
    
    VideoArea --> PreviewTab["Preview Tab"]
    VideoArea --> AnnotatedTab["Annotated Tab"]
    
    TrainingSection --> TrainingToggle["Training Mode Toggle"]
    TrainingSection --> AddPersonInput["Add Person Input"]
    TrainingSection --> TSNEButton["Visualize with TSNE Button"]
    
    IdentitySection --> PeopleTable["People/Images Table"]
```

Sources: [demos/web/index.html](), [demos/web/css/main.css]()

### 3.2 JavaScript Implementation

The `openface-demo.js` file implements the main functionality of the frontend:

1. **WebSocket Communication**: Establishes and maintains connection with the backend
2. **Webcam Handling**: Captures video frames and sends them to the server
3. **UI Updates**: Updates the interface based on server responses
4. **Training Management**: Handles adding/removing people and updating identities

Key functions in the JavaScript implementation:

| Function | Purpose |
|----------|---------|
| `sendFrameLoop()` | Periodically captures and sends frames to the server |
| `createSocket()` | Establishes WebSocket connection to the server |
| `addPersonCallback()` | Handles adding a new person to the system |
| `trainingChkCallback()` | Toggles training mode on/off |
| `updateIdentity()` | Updates the identity of a face image |
| `removeImage()` | Removes a face image from the training set |
| `viewTSNECallback()` | Requests t-SNE visualization of face representations |

Sources: [demos/web/js/openface-demo.js]()

## 4. Backend Implementation

The backend WebSocket server is implemented in Python and handles the face recognition processing.

### 4.1 WebSocket Server

The server is built using the Autobahn WebSocket library and Twisted for asynchronous processing. It implements an `OpenFaceServerProtocol` class that handles client connections and message processing.

```mermaid
classDiagram
    class OpenFaceServerProtocol {
        +images
        +training
        +people
        +svm
        +onConnect(request)
        +onOpen()
        +onMessage(payload, isBinary)
        +onClose(wasClean, code, reason)
        +loadState(jsImages, training, jsPeople)
        +processFrame(dataURL, identity)
        +trainSVM()
        +sendTSNE(people)
    }
```

Sources: [demos/web/websocket-server.py]()

### 4.2 Message Flow

The server and client communicate through a well-defined set of message types:

```mermaid
sequenceDiagram
    participant Browser
    participant WebSocketServer
    
    Browser->>WebSocketServer: Connect
    WebSocketServer->>Browser: Connection established
    
    loop RTT Measurement
        Browser->>WebSocketServer: {"type": "NULL"}
        WebSocketServer->>Browser: {"type": "NULL"}
    end
    
    Browser->>WebSocketServer: {"type": "ALL_STATE", "images": [...], "people": [...], "training": bool}
    
    loop Frame Processing
        Browser->>WebSocketServer: {"type": "FRAME", "dataURL": "data:image/jpeg;base64,...", "identity": int}
        WebSocketServer->>Browser: {"type": "PROCESSED"}
        WebSocketServer->>Browser: {"type": "IDENTITIES", "identities": [...]}
        WebSocketServer->>Browser: {"type": "ANNOTATED", "content": "data:image/png;base64,..."}
    end
    
    Browser->>WebSocketServer: {"type": "TRAINING", "val": bool}
    Browser->>WebSocketServer: {"type": "ADD_PERSON", "val": "Name"}
    Browser->>WebSocketServer: {"type": "UPDATE_IDENTITY", "hash": "...", "idx": int}
    Browser->>WebSocketServer: {"type": "REMOVE_IMAGE", "hash": "..."}
    Browser->>WebSocketServer: {"type": "REQ_TSNE", "people": [...]}
    WebSocketServer->>Browser: {"type": "TSNE_DATA", "content": "data:image/png;base64,..."}
```

Sources: [demos/web/js/openface-demo.js](), [demos/web/websocket-server.py]()

## 5. Face Recognition Process

The face recognition process involves several steps:

### 5.1 Detection and Alignment

When a frame is received, the server:
1. Decodes the base64 image data
2. Uses `AlignDlib` to detect faces in the image
3. Finds facial landmarks for each detected face
4. Aligns the face using those landmarks

```python
bb = align.getLargestFaceBoundingBox(rgbFrame)
landmarks = align.findLandmarks(rgbFrame, bb)
alignedFace = align.align(args.imgDim, rgbFrame, bb,
                          landmarks=landmarks,
                          landmarkIndices=openface.AlignDlib.OUTER_EYES_AND_NOSE)
```

Sources: [demos/web/websocket-server.py:273-281]()

### 5.2 Feature Extraction

For each aligned face:
1. The neural network generates a 128-dimensional face embedding
2. This embedding is a compact representation of the face's features
3. The embedding is used for recognition and training

```python
rep = net.forward(alignedFace)
```

Sources: [demos/web/websocket-server.py:289]()

### 5.3 Training and Recognition

The server operates in two modes:

**Training Mode:**
1. Face embeddings are stored with user-assigned identities
2. Each face is sent back to the client for display in the identity table
3. No classification is performed

**Recognition Mode:**
1. An SVM classifier is trained on all stored face embeddings
2. New faces are classified using this SVM
3. The server returns identity predictions for faces in the current frame

```mermaid
graph TD
    Start["Process Frame"] --> DetectFace["Detect Face"]
    DetectFace --> AlignFace["Align Face"]
    AlignFace --> ExtractFeatures["Extract Features (128D embedding)"]
    ExtractFeatures --> IsTraining{"Training Mode?"}
    
    IsTraining -->|"Yes"| StoreImage["Store Face with Identity"]
    StoreImage --> SendNewImage["Send NEW_IMAGE to Client"]
    
    IsTraining -->|"No"| Classify["Classify with SVM"]
    Classify --> AnnotateImage["Annotate Image with Results"]
    AnnotateImage --> SendResults["Send Results to Client"]
```

Sources: [demos/web/websocket-server.py:230-359]()

## 6. Advanced Features

### 6.1 t-SNE Visualization

The demo includes a feature to visualize face embeddings using t-SNE dimensionality reduction:

1. When requested, the server collects all face embeddings
2. Applies PCA to reduce to 50 dimensions
3. Further reduces to 2 dimensions with t-SNE
4. Creates a scatter plot with colors for different identities
5. Returns the visualization as a base64-encoded PNG

```python
X_pca = PCA(n_components=50).fit_transform(X, X)
tsne = TSNE(n_components=2, init='random', random_state=0)
X_r = tsne.fit_transform(X_pca)
```

Sources: [demos/web/websocket-server.py:196-226]()

### 6.2 SVM Training

The face recognition uses a Support Vector Machine (SVM) classifier:

1. The classifier is trained whenever recognition mode is toggled on
2. It uses a grid search to find optimal parameters
3. The classifier can distinguish between known faces and unknown people

```python
param_grid = [
    {'C': [1, 10, 100, 1000], 'kernel': ['linear']},
    {'C': [1, 10, 100, 1000], 'gamma': [0.001, 0.0001], 'kernel': ['rbf']}
]
self.svm = GridSearchCV(SVC(C=1), param_grid, cv=5).fit(X, y)
```

Sources: [demos/web/websocket-server.py:241-248]()

## 7. Frontend-Backend Integration

The complete data flow in the web demo follows this pattern:

```mermaid
graph TD
    subgraph "Frontend (Browser)"
        Webcam["Webcam Capture"] --> FrameCapture["sendFrameLoop()"]
        FrameCapture --> WebSocketClient["WebSocket Client"]
        WebSocketClient --> UIUpdate["UI Updates"]
    end
    
    subgraph "Backend (Python Server)"
        WebSocketServer["OpenFaceServerProtocol"] --> ProcessFrame["processFrame()"]
        ProcessFrame --> FaceDetection["AlignDlib Detection"]
        FaceDetection --> Features["TorchNeuralNet Feature Extraction"]
        Features --> Training{"Training Mode?"}
        
        Training -->|"Yes"| StoreFeatures["Store Face Representations"]
        Training -->|"No"| SVMClassify["SVM Classification"]
        
        StoreFeatures --> AnnotateImage["Create Annotated Image"]
        SVMClassify --> AnnotateImage
        
        AnnotateImage --> Response["WebSocket Response"]
    end
    
    WebSocketClient -->|"Frame Data"| WebSocketServer
    Response -->|"Recognition Results"| UIUpdate
```

Sources: [demos/web/js/openface-demo.js](), [demos/web/websocket-server.py]()

## 8. Usage Guide

To use the Web Demo:

1. Start the servers using `./start-servers.sh`
2. Access the demo in your browser at `https://localhost:8000` (or the configured port)
3. Allow webcam access when prompted
4. To train the system:
   - Toggle on training mode
   - Enter a name and click "Add Person"
   - Look at the camera to collect face images
   - Assign identities to the collected faces using the table
5. Toggle off training mode to activate face recognition
6. Use the "Visualize with TSNE" button to see a visualization of face embeddings

Sources: [demos/web/index.html](), [demos/web/start-servers.sh]()

## 9. Implementation Details

### 9.1 Frontend Dependencies

The web interface uses several JavaScript libraries:

| Library | Purpose |
|---------|---------|
| jQuery | DOM manipulation and AJAX |
| Bootstrap | UI components and styling |
| Handlebars | HTML templating |
| Bootstrap-toggle | Toggle switch for training mode |
| Bootstrap-dialog | Modal dialog boxes |
| jStat | Statistical functions for RTT calculation |

Sources: [demos/web/bower.json](), [demos/web/index.html:182-189]()

### 9.2 Backend Dependencies

The backend server requires:

- OpenFace core libraries
- Autobahn for WebSocket support
- Twisted for asynchronous I/O
- scikit-learn for SVM and t-SNE
- matplotlib for visualization
- numpy for numerical operations
- dlib for face detection

Sources: [demos/web/websocket-server.py:18-52]()

## 10. Conclusion

The OpenFace Web Demo provides a user-friendly interface to the core face recognition capabilities of OpenFace. It demonstrates real-time face detection, alignment, feature extraction, and recognition in a browser-based application. Through its training interface, it allows users to build a personalized face recognition system without requiring complex programming or deep learning knowledge.

The demo showcases the complete OpenFace pipeline, from raw webcam input to face recognition results, and demonstrates the practical applications of the library in interactive face recognition scenarios.

---

# Page: Command-Line Demos

# Command-Line Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demos/classifier.py](demos/classifier.py)
- [demos/compare.py](demos/compare.py)

</details>



This page documents the command-line demonstration tools included with OpenFace. These tools provide practical examples of how to use OpenFace for face comparison and classification tasks without requiring web interfaces. For information about the web-based demonstrations, see [Web Demo](#4.1).

## Overview

OpenFace includes two main command-line demo applications:

1. **compare.py** - A tool for comparing faces in images and calculating similarity
2. **classifier.py** - A tool for training face recognition models and performing classification

These demos showcase the core capabilities of OpenFace and serve as practical examples for building your own applications.

```mermaid
flowchart TD
    subgraph "Command-Line Demos"
        A["compare.py"] --> B["Face Comparison"]
        C["classifier.py"] --> D["Face Classification"]
        C --> E["Classifier Training"]
    end
    
    B --> F["Similarity Score"]
    D --> G["Identity Recognition"]
    E --> H["Trained Model"]
    
    style A stroke-width:2px
    style C stroke-width:2px
```

Sources: [demos/compare.py](), [demos/classifier.py]()

## Face Comparison Demo

The `compare.py` script demonstrates how to calculate the similarity between faces in different images, which is useful for verification tasks (determining if two faces belong to the same person).

### Usage

```
./compare.py <img1> <img2> [<img3> ...] [options]
```

### Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `imgs` | Input images (required, at least 2) | - |
| `--dlibFacePredictor` | Path to dlib's face predictor | models/dlib/shape_predictor_68_face_landmarks.dat |
| `--networkModel` | Path to Torch network model | models/openface/nn4.small2.v1.t7 |
| `--imgDim` | Image dimension for alignment | 96 |
| `--verbose` | Enable verbose output | False |

### Workflow

```mermaid
flowchart TD
    A["Input Images"] --> B["Face Detection"]
    B --> C["Face Alignment"]
    C --> D["Neural Network Forward Pass"]
    D --> E["Face Embeddings"]
    E --> F["Embedding Comparison"]
    F --> G["Squared L2 Distance"]
    
    subgraph "compare.py Functions"
        H["getRep() Function"] --> B
        H --> C
        H --> D
        I["Main Loop"] --> F
    end
    
    subgraph "OpenFace Components"
        J["align.getLargestFaceBoundingBox()"] --> B
        K["align.align()"] --> C
        L["net.forward()"] --> D
    end
```

Sources: [demos/compare.py:65-98](), [demos/compare.py:100-104]()

The script follows these steps:
1. Loads the dlib face detector and OpenFace neural network model
2. For each input image:
   - Detects the largest face in the image
   - Aligns the face using dlib's face landmark detector
   - Passes the aligned face through the neural network to get a 128-dimensional embedding
3. Computes the squared L2 distance between each pair of embeddings
4. Outputs the distance metric (lower values indicate more similar faces)

### Example

```
$ ./demos/compare.py images/person1.jpg images/person2.jpg
Comparing images/person1.jpg with images/person2.jpg.
  + Squared l2 distance between representations: 0.763
```

A distance less than 0.6 typically indicates the same person, while a distance greater than 1.0 generally indicates different people.

Sources: [demos/compare.py]()

## Face Classification Demo

The `classifier.py` script provides two main functions:
1. Training a classifier on a set of face embeddings
2. Using a trained classifier to identify people in images

### Modes

The classifier demo operates in two modes:
- **train** - For training a new classifier
- **infer** - For performing face recognition using a trained classifier

```mermaid
flowchart LR
    subgraph "classifier.py Modes"
        A["classifier.py"]
        A --> B["train mode"]
        A --> C["infer mode"]
    end
    
    B --> D["Training Data (reps.csv, labels.csv)"]
    B --> E["Classifier Models (SVM, GMM, etc.)"]
    B --> F["Trained Model (classifier.pkl)"]
    
    C --> G["Trained Model (classifier.pkl)"]
    C --> H["Input Images"]
    C --> I["Identified Faces"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
```

Sources: [demos/classifier.py:229-260]()

### Parameters

#### Common Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--dlibFacePredictor` | Path to dlib's face predictor | models/dlib/shape_predictor_68_face_landmarks.dat |
| `--networkModel` | Path to Torch network model | models/openface/nn4.small2.v1.t7 |
| `--imgDim` | Image dimension for alignment | 96 |
| `--cuda` | Enable CUDA support | False |
| `--verbose` | Enable verbose output | False |

#### Train Mode Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--ldaDim` | Dimensionality for Linear Discriminant Analysis (-1 to disable) | -1 |
| `--classifier` | Classifier type (LinearSvm, GridSearchSvm, GMM, etc.) | LinearSvm |
| `workDir` | Directory containing reps.csv and labels.csv | - |

#### Infer Mode Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `classifierModel` | Path to the trained classifier model (.pkl file) | - |
| `imgs` | Input images | - |
| `--multi` | Detect and recognize multiple faces in images | False |

Sources: [demos/classifier.py:208-260]()

### Training Mode Workflow

```mermaid
flowchart TD
    A["Training Data Directory"] --> B["labels.csv"]
    A --> C["reps.csv"]
    
    B --> D["LabelEncoder"]
    C --> E["Load Embeddings"]
    
    D --> F["Encoded Labels"]
    E --> G["Embedding Matrix"]
    
    F --> H["Classifier Training"]
    G --> H
    
    H --> I["Classifier Selection"]
    I --> J1["LinearSvm"]
    I --> J2["GridSearchSvm"]
    I --> J3["GMM"]
    I --> J4["RadialSvm"]
    I --> J5["..."]
    
    H --> K["Optional LDA Dimensionality Reduction"]
    
    H --> L["Save Classifier Model (classifier.pkl)"]
    
    subgraph "train() Function"
        D
        E
        F
        G
        H
        I
        K
        L
    end
```

Sources: [demos/classifier.py:103-171]()

The training mode:
1. Loads face embeddings and their corresponding labels from CSV files
2. Encodes class labels into numeric format
3. Trains a classifier using the specified algorithm (SVM, GMM, etc.)
4. Optionally applies dimensionality reduction using LDA
5. Saves the trained classifier model to a pickle file

### Inference Mode Workflow

```mermaid
flowchart TD
    A["Input Images"] --> B["Face Detection"]
    B --> C["Face Alignment"]
    C --> D["Neural Network Forward Pass"]
    D --> E["Face Embeddings"]
    
    F["Trained Classifier Model"] --> G["Load Model"]
    G --> H["LabelEncoder"]
    G --> I["Classifier"]
    
    E --> J["Predict Identity"]
    I --> J
    J --> K["Confidence Score"]
    H --> L["Convert Label to Name"]
    K --> M["Output Prediction"]
    L --> M
    
    subgraph "getRep() Function"
        B
        C
        D
        E
    end
    
    subgraph "infer() Function"
        G
        J
        K
        L
        M
    end
```

Sources: [demos/classifier.py:54-100](), [demos/classifier.py:174-203]()

The inference mode:
1. Loads a pre-trained classifier model
2. For each input image:
   - Detects faces (largest face or all faces with `--multi`)
   - Aligns each detected face
   - Generates face embeddings using the neural network
   - Classifies each face using the trained model
   - Outputs the predicted identity and confidence score

### Examples

#### Training a Classifier

```
$ ./demos/classifier.py train --classifier LinearSvm ./generated-embeddings/
Loading embeddings.
Training for 10 classes.
Saving classifier to './generated-embeddings/classifier.pkl'
```

#### Using a Classifier for Recognition

```
$ ./demos/classifier.py infer ./generated-embeddings/classifier.pkl images/test.jpg

=== images/test.jpg ===
Predict John Smith with 0.93 confidence.
```

#### Multiple Face Recognition

```
$ ./demos/classifier.py infer ./generated-embeddings/classifier.pkl images/group.jpg --multi

=== images/group.jpg ===
List of faces in image from left to right
Predict Jane Doe @ x=142 with 0.87 confidence.
Predict John Smith @ x=384 with 0.92 confidence.
```

Sources: [demos/classifier.py]()

## Common Components and Implementation Details

Both command-line demos share several key components:

```mermaid
flowchart TD
    subgraph "Common Components"
        A["AlignDlib"] --> B["Face Detection"]
        A --> C["Face Alignment"]
        D["TorchNeuralNet"] --> E["Face Embedding Generation"]
    end
    
    subgraph "Implementations"
        F["compare.py"] --> A
        F --> D
        G["classifier.py"] --> A
        G --> D
    end
    
    subgraph "Dependencies"
        H["dlib Models"] --> A
        I["Torch Models"] --> D
    end
```

Sources: [demos/compare.py:57-59](), [demos/classifier.py:281-283]()

Key implementation details:
1. Both use `AlignDlib` for face detection and alignment
2. Both use `TorchNeuralNet` for generating face embeddings
3. Both load pre-trained models from the `models/` directory
4. `classifier.py` additionally uses scikit-learn for classification algorithms

## Preparing Input Data for Classification Training

To train a classifier, you need:
1. A directory with face embeddings (`reps.csv`)
2. A file mapping those embeddings to identities (`labels.csv`)

These files are typically generated using the `batch-represent` tool (see [Data Preparation](#5.1)). The format is:

- `reps.csv`: CSV file where each row is a 128-dimensional face embedding
- `labels.csv`: CSV file where each row contains a path to the original image

## Best Practices

1. **Classifier Selection**: 
   - For most applications, `LinearSvm` provides a good balance of accuracy and performance
   - `GridSearchSvm` may provide marginally better results at the cost of longer training time

2. **Multiple Face Detection**:
   - Use the `--multi` flag with `classifier.py infer` when images may contain multiple faces

3. **Comparison Thresholds**:
   - For `compare.py`, squared L2 distances:
     - < 0.6: Same person (high confidence)
     - 0.6-1.0: Possible match (low confidence)
     - > 1.0: Different people

4. **Performance Considerations**:
   - Enable CUDA with `--cuda` for faster neural network processing (requires GPU support)
   - Adjust image dimensions with `--imgDim` (higher values may increase accuracy but reduce speed)

Sources: [demos/classifier.py:117-124]()

## Integration with Other Components

These command-line demos demonstrate the core capabilities that are also used in other OpenFace components:

- The face alignment and neural network components used in these demos are the same ones used in the web demo
- The classification workflow is similar to what would be used in a real-time face recognition system
- The scripts provide a foundation for building custom applications on top of OpenFace

For more information on building custom applications, see [Custom Applications](#7.2).

---

# Page: Visualization Tools

# Visualization Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [demos/sphere.py](demos/sphere.py)
- [docs/demo-4-sphere.md](docs/demo-4-sphere.md)
- [docs/models-and-accuracies.md](docs/models-and-accuracies.md)
- [models/get-models.sh](models/get-models.sh)
- [tests/__init__.py](tests/__init__.py)

</details>



This page documents the visualization tools available in the OpenFace framework. These tools help users understand and interpret face recognition data through graphical representations. For information about evaluation metrics without visualizations, see [Model Evaluation](#5.3).

## 1. Overview of Visualization Capabilities

OpenFace provides several visualization tools to help researchers and developers better understand face recognition data, including:

1. Real-time face embedding visualization
2. ROC curve generation for model performance evaluation 
3. Various debugging and demonstration visualizations

```mermaid
flowchart TD
    A["Input Images"] --> B["Face Detection & Alignment"]
    B --> C["Neural Network Feature Extraction"]
    C --> D["Face Embedding Vectors"]
    
    D --> E["3D Embedding Visualization"]
    D --> F["ROC Curve Generation"]
    D --> G["Classification Results"]

    subgraph "Visualization Tools"
        E
        F
        G
    end
```

Sources: [demos/sphere.py](), [docs/demo-4-sphere.md](), [docs/models-and-accuracies.md]()

## 2. Real-Time 3D Embedding Visualization

The most advanced visualization tool in OpenFace is the real-time 3D embedding visualization, implemented in the `sphere.py` demo.

### 2.1 Purpose and Capabilities

This visualization tool:
- Projects face embeddings onto a 3D sphere in real-time
- Displays the sphere visualization on top of the camera feed
- Tracks faces across frames for smooth visualization
- Color-codes embeddings based on face position in the frame
- Connects face embeddings to their 3D coordinates with projection lines

```mermaid
sequenceDiagram
    participant Camera as "Camera Feed"
    participant Detection as "Face Detection"
    participant Alignment as "Face Alignment"
    participant Network as "Neural Network"
    participant Tracker as "Face Tracker"
    participant Sphere as "Sphere Visualization"
    
    Camera->>Detection: Video frame
    Detection->>Alignment: Detected faces
    Alignment->>Network: Aligned faces
    Network->>Tracker: 3D embeddings
    Tracker->>Sphere: Tracked embeddings
    Sphere->>Camera: Overlay visualization
```

Sources: [demos/sphere.py:148-287](), [docs/demo-4-sphere.md:1-46]()

### 2.2 Implementation Details

The sphere visualization uses several key techniques:

1. **Face embedding**: Uses a special 3D embedding model (rather than the standard 128-dimensional embeddings)
2. **3D to 2D projection**: Uses isometric projection to render 3D points on a 2D canvas
3. **Face tracking**: Uses dlib's correlation tracker to track faces across frames
4. **Embedding smoothing**: Applies dampening to embeddings to reduce jitter

```mermaid
flowchart TB
    subgraph "sphere.py"
        A["getRep() - Get face representations"]
        B["projectS() & projectC() - 3D projection functions"]
        C["draw() - Render 3D sphere visualization"]
        D["Tracker class - Track faces across frames"]
    end
    
    subgraph "OpenFace Core"
        E["AlignDlib - Face alignment"]
        F["TorchNeuralNet - Neural network for embeddings"]
    end
    
    subgraph "External Libraries"
        G["OpenCV - Image processing & drawing"]
        H["dlib - Face detection & tracking"]
        I["Matplotlib - Colormaps"]
    end
    
    A --> C
    B --> C
    D --> A
    E --> A
    F --> A
    G --> C
    H --> D
    I --> C
```

Sources: [demos/sphere.py:24-147](), [docs/demo-4-sphere.md:31-72]()

### 2.3 Usage Instructions

To run the sphere visualization demo:

1. Install OpenFace (see [Installation and Setup](#2))
2. Download the 3D model from the OpenFace storage server
3. Run the demo with appropriate command-line arguments

The main command-line arguments include:
- `--networkModel`: Path to the 3D neural network model (default: `nn4.small2.3d.v1.t7`)
- `--dlibFacePredictor`: Path to dlib's face predictor
- `--captureDevice`: Camera device ID (0 for laptop webcam, 1 for USB camera)
- `--width` and `--height`: Video dimensions
- `--cuda`: Use CUDA for neural network computation

Sources: [demos/sphere.py:149-180](), [docs/demo-4-sphere.md:74-82]()

## 3. Evaluation Visualizations

OpenFace also provides tools for visualizing model performance, primarily through ROC curves.

### 3.1 ROC Curve Generation

The evaluation scripts generate ROC (Receiver Operating Characteristic) curves to visualize model performance on benchmark datasets like LFW (Labeled Faces in the Wild).

```mermaid
flowchart LR
    A["Aligned Face Images"] --> B["batch-represent"]
    B["batch-represent"] --> C["Face Embeddings"]
    C --> D["evaluation/lfw.py"]
    D --> E["ROC Curve"]
    E --> F["Accuracy Metrics"]
    
    subgraph "Evaluation Visualization"
        D
        E
        F
    end
```

Sources: [docs/models-and-accuracies.md:67-99]()

### 3.2 Running Evaluation Visualizations

To generate ROC curves for model evaluation:

1. Prepare the dataset (e.g., LFW dataset)
2. Align the faces using `align-dlib.py`
3. Generate face representations using `batch-represent`
4. Run the evaluation script (e.g., `lfw.py`)
5. View the generated ROC curve in the output directory

Example workflow:
```
./util/align-dlib.py data/lfw/raw align outerEyesAndNose data/lfw/dlib-affine-sz:96 --size 96
./batch-represent/main.lua -outDir evaluation/lfw.nn4.small2.v1.reps -model models/openface/nn4.small2.v1.t7 -data data/lfw/dlib-affine-sz:96
./evaluation/lfw.py nn4.small2.v1 lfw.nn4.small2.v1.reps
```

Sources: [docs/models-and-accuracies.md:101-120]()

## 4. Technical Implementation

### 4.1 3D Sphere Visualization Implementation

The 3D sphere visualization uses several mathematical functions to project 3D coordinates onto a 2D canvas:

| Function | Purpose |
|----------|---------|
| `projectS(rho, theta, z)` | Projects spherical coordinates to 2D |
| `projectC(x, y, z)` | Projects Cartesian coordinates to 2D |
| `draw(pts, clrs, cSz)` | Renders the sphere with embedded points |

The face tracking uses the `Tracker` class to maintain face positions and smoothly update embeddings:

| Method | Purpose |
|----------|---------|
| `__init__(img, bb, rep)` | Initializes a tracker with an image, bounding box, and representation |
| `updateRep(rep)` | Updates the face representation with dampening |
| `overlap(bb)` | Detects if a new bounding box overlaps with the tracked one |
| `ping()` | Increments a counter to detect when faces are no longer present |

Sources: [demos/sphere.py:75-93](), [demos/sphere.py:96-146](), [demos/sphere.py:195-212]()

### 4.2 Integration with OpenFace Pipeline

The visualization tools integrate with the core OpenFace pipeline as follows:

```mermaid
flowchart TB
    subgraph "Core OpenFace Pipeline"
        A["Face Detection (dlib)"]
        B["Face Alignment (AlignDlib)"]
        C["Feature Extraction (Neural Network)"]
        D["Face Embeddings"]
    end
    
    subgraph "Visualization Layer"
        E["Real-time Sphere Visualization"]
        F["ROC Curve Generation"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
```

Sources: [demos/sphere.py](), [docs/models-and-accuracies.md]()

## 5. Model Downloading for Visualizations

To use the visualization tools, you need to download the appropriate models:

### 5.1 Standard OpenFace Models

The standard models are downloaded using the `get-models.sh` script:

```bash
./models/get-models.sh
```

This script downloads:
- dlib's face landmark predictor
- dlib's face detector
- OpenFace neural network models

### 5.2 3D Embedding Model

For the sphere visualization, you need a special 3D embedding model:

```bash
wget https://storage.cmusatyalab.org/openface-models/nn4.small2.3d.v1.t7
```

This model is specifically trained to produce 3-dimensional embeddings that can be visualized directly.

Sources: [models/get-models.sh:1-129](), [docs/demo-4-sphere.md:74-82](), [demos/sphere.py:157-163]()

## 6. Customization

The visualization tools can be customized for different applications:

- The sphere visualization can be modified to use different colormap schemes
- The projection functions can be adjusted to create different visual effects
- The tracking parameters can be tuned for different performance characteristics
- The evaluation visualizations can be extended to include additional metrics

For example, to change the colormap in the sphere visualization, modify the color mapping line in `sphere.py`:

```python
color_np = cm.Set1(centerI)  # Change Set1 to a different matplotlib colormap
```

Sources: [demos/sphere.py:236-237]()

## 7. Limitations and Performance Considerations

The visualization tools have some limitations to be aware of:

1. The 3D embedding visualization uses a simplified model and doesn't have the same accuracy as the standard 128-dimensional embeddings
2. The real-time visualization can be computationally intensive, reducing frame rates
3. Detection and recognition are the bottlenecks for visualization performance
4. The sphere visualization quality depends on the camera and lighting conditions

To improve performance, consider:
- Running on hardware with GPU support (using the `--cuda` flag)
- Reducing the resolution of the input video
- Adjusting the frequency of face detection operations

Sources: [docs/demo-4-sphere.md:45-46](), [docs/demo-4-sphere.md:69-72]()

---

# Page: Training

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/demo-3-classifier.md](docs/demo-3-classifier.md)
- [docs/training-new-models.md](docs/training-new-models.md)
- [docs/visualizations.md](docs/visualizations.md)
- [training/attic/sanitize.lua](training/attic/sanitize.lua)
- [training/model.lua](training/model.lua)
- [training/train.lua](training/train.lua)

</details>



This document provides a comprehensive overview of the training process in OpenFace. It covers how to train the deep neural network models that generate face embeddings, which is distinct from training a classifier on top of those embeddings. For information about training classifiers with pre-trained embeddings, see [Demo Applications](#4).

## Training Workflow Overview

Training a new face recognition model in OpenFace follows a structured workflow from raw data preparation to model evaluation:

```mermaid
flowchart TD
    A["Raw Image Dataset"] --> B["Face Alignment (align-dlib.py)"]
    B --> C["Aligned Images"]
    
    subgraph "Neural Network Training"
        C --> D["main.lua: Train with Triplet Loss"]
        D --> E["Model Checkpoints"]
        E --> F["Final Trained Model"]
    end
    
    F --> G["batch-represent: Generate Embeddings"]
    G --> H["Evaluation"]
    G --> I["Classifier Training (Optional)"]
```

Sources: [docs/training-new-models.md:11-30]()

## Data Preparation

Before training the neural network, you need to prepare your image dataset:

1. **Create raw image directory structure**: Images from different people should be in different subdirectories.
   ```
   data/mydataset/raw/
   ├── person-1/
   │   ├── image-1.jpg
   │   ├── image-2.png
   │   └── ...
   ├── person-2/
   │   └── ...
   ```

2. **Remove evaluation identities**: If computing LFW accuracies, remove LFW identities from your dataset.

3. **Align faces**: Run the face alignment script to prepare the training data.
   ```
   ./util/align-dlib.py <path-to-raw-data> align outerEyesAndNose <path-to-aligned-data> --size 96
   ```

4. **Prune insufficient data**: Remove directories with too few images.
   ```
   ./util/prune-dataset.py <path-to-aligned-data> --numImagesThreshold 3
   ```

Sources: [docs/training-new-models.md:28-68]()

## Triplet-Based Neural Network Training

The OpenFace training system uses triplet loss to learn face embeddings where images of the same person are close together while images of different people are far apart.

```mermaid
flowchart LR
    A["Image Batch"] --> B["Neural Network"]
    B --> C["Face Embeddings"]
    
    subgraph "Triplet Loss Calculation"
        C --> D["Extract Triplets (anchor, positive, negative)"]
        D --> E["Calculate Distance Differences"]
        E --> F["Apply Margin (alpha)"]
        F --> G["Compute Loss"]
    end
    
    G --> H["Backpropagation"]
    H --> I["Model Update"]
    I --> A
```

### Training Process Flow

1. **Batch Creation**: For each training batch, the system:
   - Selects `peoplePerBatch` different identities
   - Samples `imagesPerPerson` images for each identity
   - Creates a batch of size `peoplePerBatch × imagesPerPerson`

2. **Triplet Selection**: The training algorithm:
   - Computes embeddings for all images in the batch
   - For each anchor image, selects positive pairs (same person)
   - Finds hard negative examples (different person, but close in embedding space)
   - Only uses triplets that violate the margin constraint (`α`)

3. **Optimization**: Updates the model using the selected triplets with Adam optimizer

Sources: [training/train.lua:36-87](), [training/train.lua:140-259]()

## Training Configuration

The training is managed by `training/main.lua` with configuration options in `training/opts.lua`:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `peoplePerBatch` | Number of identities per batch | 15 |
| `imagesPerPerson` | Images per identity in each batch | 20 |
| `alpha` | Margin in triplet loss | 0.2 |
| `epochSize` | Batches per epoch | - |
| `cuda` | Use CUDA GPU acceleration | - |
| `cudnn` | Use cuDNN for GPU acceleration | - |
| `embSize` | Size of face embedding vector | 128 |

**Resource Requirements:**
- Training consumes approximately 12GB of GPU memory with default settings
- Training typically takes a day on a Tesla K40 GPU
- Large datasets (>500K images) are recommended for best results

Sources: [docs/training-new-models.md:70-79](), [training/train.lua:19-35]()

## Model Management

### Saving Models

The training process automatically saves models after each epoch:

```mermaid
flowchart TD
    A["Training Loop"] --> B["Complete Epoch"]
    B --> C["Check for NaNs"]
    C --> D["Save Model State"]
    D --> E["Save Optimizer State"]
    E --> A
    
    D --> F["model_N.t7"]
    E --> G["optimState_N.t7"]
```

Models are saved in the `work` directory as `model_[epoch].t7` files.

Sources: [training/train.lua:90-134]()

### Resuming Training

Training can be resumed from a saved model checkpoint:

```
./training/main.lua -retrain path/to/model_N.t7 -epochNumber N -manualSeed X
```

Where:
- `path/to/model_N.t7` is the model checkpoint
- `N` is the epoch number to continue from
- `X` is a different random seed for image sampling

Sources: [docs/training-new-models.md:87-93](), [training/model.lua:22-36]()

## Analyzing Training Results

After training, you can analyze the results:

1. **Visualize Loss**: Use `training/plot-loss.py` to visualize training loss over time

2. **Generate Embeddings**: Use batch-represent to generate embeddings for evaluation:
   ```
   ./batch-represent/main.lua -outDir features -data aligned-images
   ```

3. **Visualize Embeddings**: Use t-SNE to visualize the resulting embeddings:
   ```
   ./util/tsne.py features --names <name1> <name2> ...
   ```

4. **Evaluate Performance**: Test accuracy on standard benchmarks like LFW

Sources: [docs/training-new-models.md:94-98](), [docs/visualizations.md:1-66]()

## Model Architecture

OpenFace uses a deep convolutional neural network architecture for face embedding. The model architecture is defined in separate model definition files:

```mermaid
flowchart TD
    A["Input Image (96×96)"] --> B["Convolutional Layers"]
    B --> C["Pooling Layers"]
    C --> D["Inception Modules"]
    D --> E["Linear Layer"]
    E --> F["L2 Normalization"]
    F --> G["Face Embedding (128-dim)"]
```

The architectures are inspired by Google's FaceNet but optimized for performance and accuracy trade-offs. During model setup, the following happens:

1. Load model definition
2. Create model instance
3. Configure triplet loss criterion with margin `alpha`
4. Transfer to GPU if CUDA is enabled
5. Apply optimization settings

Sources: [training/model.lua:22-63]()

## Common Issues and Best Practices

1. **Memory Management**: If running out of GPU memory, reduce `peoplePerBatch` and `imagesPerPerson`

2. **Training Cache**: Metadata about the dataset is cached in `training/work/trainCache.t7`. Delete this file if you change your dataset.

3. **No Triplets Found**: If the log shows "nTripsFound == 0", the model may be stuck in a local minimum. Try adjusting the learning rate or using a different initialization.

4. **NaN Values**: The training script checks for NaN values which can indicate numerical instability. If detected, training will stop.

Sources: [training/train.lua:90-99](), [docs/training-new-models.md:81-85]()

---

# Page: Data Preparation

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [batch-represent/dataset.lua](batch-represent/dataset.lua)
- [docs/demo-3-classifier.md](docs/demo-3-classifier.md)
- [docs/training-new-models.md](docs/training-new-models.md)
- [docs/visualizations.md](docs/visualizations.md)
- [training/data.lua](training/data.lua)
- [training/dataset-issue-132.lua](training/dataset-issue-132.lua)
- [training/dataset.lua](training/dataset.lua)
- [util/align-dlib.py](util/align-dlib.py)
- [util/detect-outliers.py](util/detect-outliers.py)
- [util/tsne.py](util/tsne.py)

</details>



This page explains how to prepare data for training new OpenFace models. Data preparation is a critical first step in the model training pipeline that involves organizing raw images, preprocessing them to detect and align faces, and optionally cleaning the dataset to ensure high-quality training.

For information about the actual training process after data preparation, see [Training Process](#5.2).

## Overview of Data Preparation Pipeline

The data preparation pipeline consists of several sequential steps that transform raw facial images into a format suitable for neural network training. The following diagram illustrates this process:

```mermaid
flowchart TD
    A["Raw Image Collection"] --> B["Directory Organization"]
    B --> C["Face Detection & Alignment"]
    C --> D["Dataset Cleaning"]
    D --> E["Feature Representation\n(Optional for some workflows)"]
    
    subgraph "Tools"
        F["align-dlib.py"] --- C
        G["prune-dataset.py"] --- D
        H["detect-outliers.py"] --- D
        I["batch-represent/main.lua"] --- E
    end
    
    style A fill:#f5f5f5,stroke:#333,stroke-width:1px
    style B fill:#f5f5f5,stroke:#333,stroke-width:1px
    style C fill:#f5f5f5,stroke:#333,stroke-width:1px
    style D fill:#f5f5f5,stroke:#333,stroke-width:1px
    style E fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [docs/training-new-models.md:26-69](), [util/align-dlib.py:79-139](), [docs/demo-3-classifier.md:19-59]()

## 1. Directory Organization

The first step in data preparation is to organize your raw images in a specific directory structure where images from different people are in different subdirectories.

### Directory Structure Requirements

```mermaid
graph TD
    A["data/mydataset/raw/"] --> B["person-1/"]
    A --> C["person-2/"]
    A --> D["..."]
    A --> E["person-m/"]
    
    B --> F["image-1.jpg"]
    B --> G["image-2.png"]
    B --> H["..."]
    B --> I["image-p.png"]
    
    E --> J["image-1.png"]
    E --> K["image-2.jpg"]
    E --> L["..."]
    E --> M["image-q.png"]
```

Key requirements:
- Each person's images must be in a separate subdirectory
- The names of labels or images do not matter
- Each person can have a different number of images
- Images should be in `jpg` or `png` format with lowercase extensions

Sources: [docs/training-new-models.md:28-50](), [docs/demo-3-classifier.md:21-43]()

## 2. Face Detection and Alignment

After organizing the raw images, the next step is to detect faces in the images and align them using facial landmarks.

### Alignment Process

The `align-dlib.py` utility is used for this step. It uses dlib's face detection and OpenFace's `AlignDlib` to:
1. Detect faces in the raw images
2. Identify facial landmarks
3. Align faces based on these landmarks
4. Resize the aligned faces to a consistent size (typically 96x96 pixels)

```mermaid
sequenceDiagram
    participant R as "Raw Image"
    participant D as "DlibFaceDetector"
    participant L as "LandmarkDetector"
    participant A as "AlignDlib"
    participant O as "Aligned Output"
    
    R->>D: Input image
    D->>D: Detect largest face bounding box
    D->>L: Bounding box
    L->>L: Identify facial landmarks
    L->>A: Landmarks
    A->>A: Transform image based on landmarks
    A->>A: Resize to target dimensions
    A->>O: Save aligned face
```

### Running the Alignment Tool

To run the alignment process in parallel (recommended for large datasets):

```
for N in {1..8}; do 
    ./util/align-dlib.py <path-to-raw-data> align outerEyesAndNose <path-to-aligned-data> --size 96 & 
done
```

Where:
- `<path-to-raw-data>`: Path to the directory containing raw images
- `outerEyesAndNose`: Landmark selection method (alternative: `innerEyesAndBottomLip`)
- `<path-to-aligned-data>`: Output directory for aligned images
- `--size 96`: Target size for aligned images (96x96 pixels)
- `{1..8}`: Number of parallel processes (adjust based on available computing resources)

Sources: [util/align-dlib.py:79-139](), [util/align-dlib.py:142-174](), [docs/training-new-models.md:53-63]()

## 3. Dataset Cleaning

After alignment, the dataset may need cleaning to ensure optimal training results.

### Removing Directories with Few Images

Directories with too few images per person should be removed as they may not provide enough data for effective training:

```
./util/prune-dataset.py <path-to-aligned-data> --numImagesThreshold 3
```

This removes directories containing fewer than 3 images.

### Detecting and Removing Outliers

Outlier detection can identify images that are not of the same person within a directory:

```
./util/detect-outliers.py --threshold 0.9 --delete <directory>
```

This tool:
1. Generates face embeddings for all images in the directory
2. Computes the mean embedding
3. Calculates the Euclidean distance from each image's embedding to the mean
4. Identifies and optionally deletes images with distances greater than the threshold

Sources: [docs/training-new-models.md:62-63](), [util/detect-outliers.py:43-83](), [docs/demo-3-classifier.md:51-54]()

## 4. Generating Feature Representations (Optional)

For some workflows (like classifier training or visualization), you'll need to generate feature representations:

```
./batch-represent/main.lua -outDir <feature-directory> -data <path-to-aligned-data>
```

This creates two files in the specified output directory:
- `reps.csv`: Feature representations (embeddings) for each image
- `labels.csv`: Corresponding labels for each representation

These representations can be used for:
- Training classifiers
- Creating visualizations
- Evaluating the model

Sources: [docs/demo-3-classifier.md:56-58](), [docs/visualizations.md:56-59]()

## 5. Special Data Preparation Requirements

### For LFW Evaluation

When training a model for evaluation on the Labeled Faces in the Wild (LFW) dataset, you should remove all LFW identities from your training dataset to prevent data leakage:

```
python remove-lfw-names.py <path-to-raw-data>
```

This script uses string matching to identify and remove identities that appear in the LFW dataset.

### For Visualization with t-SNE

If preparing data for t-SNE visualization:

1. Follow the standard preparation steps (organize, align, clean)
2. Generate representations as described in section 4
3. Run the t-SNE visualization script:

```
./util/tsne.py <feature-directory> --names <name 1> ... <name n>
```

This creates a t-SNE visualization in `<feature-directory>/tsne.pdf`.

Sources: [docs/training-new-models.md:54-56](), [docs/visualizations.md:60-65](), [util/tsne.py:25-48]()

## Data Loading During Training

During training, the `dataLoader` class (implemented in `training/dataset.lua`) handles loading and sampling from the prepared dataset.

### Key Dataset Loading Functions

| Function | Purpose |
|----------|---------|
| `dataset:__init(...)` | Initializes the dataset with paths, sample size, etc. |
| `dataset:getByClass(class)` | Retrieves a random image from a specific class |
| `dataset:sample(quantity)` | Samples random images from the dataset |
| `dataset:sampleTriplet(quantity)` | Samples triplets (anchor, positive, negative) for triplet loss training |
| `dataset:samplePeople(peoplePerBatch, imagesPerPerson)` | Samples batches of people with multiple images per person |

The training process uses these functions to create batches for training the neural network with triplet loss.

Sources: [training/dataset.lua:82-292](), [training/dataset.lua:389-458]()

## Data Caching and Performance Considerations

When working with large datasets, be aware of the following:

1. **Metadata Caching**: Metadata about on-disk data is cached in `training/work/trainCache.t7`. If your data directory changes, delete this file so it can be regenerated.

2. **Memory Usage**: GPU memory usage during training is determined by the `-peoplePerBatch` and `-imagesPerPerson` parameters, which control the mini-batch size.

3. **Disk Space**: Alignment creates a new copy of all images, so ensure you have sufficient disk space.

4. **File Count**: The dataset loading process works best with a reasonable number of files per directory (several thousand is fine, but millions may cause issues).

Sources: [docs/training-new-models.md:81-85](), [docs/training-new-models.md:75-79]()

---

# Page: Training Process

# Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/demo-3-classifier.md](docs/demo-3-classifier.md)
- [docs/training-new-models.md](docs/training-new-models.md)
- [docs/visualizations.md](docs/visualizations.md)
- [training/attic/sanitize.lua](training/attic/sanitize.lua)
- [training/attic/test.lua](training/attic/test.lua)
- [training/donkey.lua](training/donkey.lua)
- [training/main.lua](training/main.lua)
- [training/model.lua](training/model.lua)
- [training/opts.lua](training/opts.lua)
- [training/train.lua](training/train.lua)

</details>



This document describes the process of training neural network models in OpenFace. The training process focuses specifically on the deep neural network (DNN) that produces face embeddings, which are compact vector representations of facial features. This is distinct from training a classifier that uses these embeddings, which is covered in [Demo Applications](#4.2) and [Face Classification and Comparison](#3.3).

## Overview of the Training Pipeline

OpenFace's training system uses triplet loss to train deep neural networks to generate discriminative face embeddings. The training procedure optimizes the network so that images of the same person are mapped to similar locations in the embedding space, while images of different people are mapped further apart.

```mermaid
flowchart TD
    A["Raw Images"] --> B["Pre-processed Aligned Faces"]
    B --> C["Training Dataset"]
    
    subgraph "Training Loop"
        C --> D["Sample People/Images"]
        D --> E["Generate Embeddings"]
        E --> F["Select Hard Triplets"]
        F --> G["Compute Triplet Loss"]
        G --> H["Update Network Weights"]
        H --> D
    end
    
    C -.-> I["Epoch Complete"]
    I --> J["Save Model"]
    J --> K["Test Performance"]
    K --> L["Continue Training?"]
    L -- "Yes" --> C
    L -- "No" --> M["Final Model"]
```

Sources: [training/main.lua:41-50](), [training/train.lua:36-87]()

## Prerequisites and System Requirements

### Hardware Requirements

Training is computationally and memory intensive. The default configuration requires:
- A CUDA-capable GPU with at least 12GB of memory
- Sufficient CPU RAM for data loading and preprocessing

Memory usage can be adjusted by changing the `-peoplePerBatch` and `-imagesPerPerson` parameters, which default to 15 and 20 respectively.

### Dataset Requirements

For meaningful improvements in the face embedding quality:
- Large datasets (>500k images) are recommended
- Images should be organized by identity (person)
- Each identity should have multiple images (at least 3)

Sources: [docs/training-new-models.md:20-24](), [docs/training-new-models.md:75-79]()

## Data Preparation and Organization

Before starting the training process, data must be properly organized and preprocessed. For detailed instructions on data preparation, refer to [Data Preparation](#5.1).

The dataset structure should be:

```
data/dataset/
├── person-1/
│   ├── image-1.jpg
│   ├── image-2.jpg
│   └── ...
├── person-2/
│   ├── image-1.jpg
│   ├── image-2.jpg
│   └── ...
└── ...
```

Sources: [docs/training-new-models.md:28-50]()

## Training Configuration

The training configuration is defined in [training/opts.lua](), which provides various command-line options to customize the training process.

### Key Training Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `-data` | `~/openface/data/casia-facescrub/dlib-affine-sz:96` | Path to the aligned image dataset |
| `-save` | Auto-generated timestamp | Directory to save experiment results |
| `-nEpochs` | 1000 | Total number of epochs to train |
| `-epochSize` | 250 | Number of batches per epoch |
| `-peoplePerBatch` | 15 | Number of people to sample in each mini-batch |
| `-imagesPerPerson` | 20 | Number of images to sample per person in each mini-batch |
| `-alpha` | 0.2 | Margin in triplet loss function |
| `-cuda` | true | Use CUDA for GPU acceleration |

Sources: [training/opts.lua:17-55]()

## Training Process in Detail

The training process is implemented in Lua using Torch and follows these main steps:

### 1. Initialization and Setup

```mermaid
flowchart TD
    A["main.lua: Entry Point"] --> B["Parse Configuration Options"]
    B --> C["Setup CUDA/GPU Environment"]
    C --> D["Load Training Data"]
    D --> E["Initialize Model"]
    E --> F["Configure Optimization"]
    F --> G["Begin Training Loop"]
```

Sources: [training/main.lua:10-41](), [training/model.lua:22-63]()

### 2. Training Loop

The core training loop is executed once per epoch and consists of:

1. **Batch Sampling**: For each batch, the system samples `peoplePerBatch` different people and `imagesPerPerson` images of each person.

2. **Embedding Generation**: The current model processes these images to generate face embeddings.

3. **Triplet Selection**: From the embeddings, the system selects "hard triplets" that consist of:
   - An anchor image (a)
   - A positive image (p) of the same person
   - A negative image (n) of a different person, where the negative is "hard" because it's currently close to the anchor

4. **Loss Calculation**: The triplet loss is calculated as `max(0, d(a,p)² - d(a,n)² + alpha)`, where:
   - `d(a,p)` is the Euclidean distance between anchor and positive embeddings
   - `d(a,n)` is the Euclidean distance between anchor and negative embeddings
   - `alpha` is the margin parameter (default 0.2)

5. **Weight Update**: The network parameters are updated using the Adam optimizer to minimize the triplet loss.

Sources: [training/train.lua:36-87](), [training/train.lua:140-259]()

### 3. Hard Triplet Selection

A critical component of the training process is the selection of "hard triplets." The algorithm:

1. Calculates pairwise distances between all embeddings in a batch
2. For each anchor-positive pair (same identity), finds negative examples (different identity) that are closer to the anchor than the positive plus the margin
3. Randomly selects one of these "hard negatives" to form a triplet

This approach focuses the training on challenging examples that will most improve the model's discriminative ability.

```mermaid
flowchart TD
    A["Embeddings from Batch"] --> B["For Each Person"]
    B --> C["For Each Anchor Image"]
    C --> D["For Each Positive Image (Same Person)"]
    D --> E["Find All Hard Negative Images (Different Person)"]
    E --> F["d(a,n)² < d(a,p)² + alpha"]
    F --> G["Randomly Select One Hard Negative"]
    G --> H["Create Triplet (a,p,n)"]
    H --> I["Add to Training Triplets"]
    I --> J["Update Network with Selected Triplets"]
```

Sources: [training/train.lua:174-212]()

## Model Saving and Evaluation

### Model Saving

After each epoch, the model is saved to disk with a filename including the epoch number. The saving process:

1. Checks the model for NaN values
2. Removes CUDA-specific components if present
3. Clears the model state to reduce file size
4. Saves the model and optimizer state

Sources: [training/train.lua:90-134]()

### Testing and Evaluation

If the `-testing` option is enabled, the model is evaluated after each epoch on a test dataset (typically the LFW dataset) to measure face verification accuracy.

Sources: [training/main.lua:46-48]()

## Resuming Interrupted Training

To resume training from a saved model:

1. Use the `-retrain` option with the path to the saved model
2. Set the `-epochNumber` to the correct value
3. Use a different `-manualSeed` to ensure different data sampling

Example command:
```
th main.lua -retrain /path/to/model_25.t7 -epochNumber 26 -manualSeed 42
```

Sources: [docs/training-new-models.md:87-93]()

## Monitoring Training Progress

Training progress can be monitored through:

1. Console output showing triplet loss per batch and epoch
2. Log files saved in the specified `-save` directory
3. Using the `plot-loss.py` script to visualize the training loss over time

Sources: [training/train.lua:255-259](), [docs/training-new-models.md:94-98]()

## Common Issues and Troubleshooting

### Memory Issues

If encountering GPU memory errors:
- Reduce `-peoplePerBatch` and/or `-imagesPerPerson` values
- Ensure other GPU processes aren't consuming memory

### Training Cache Issues

If the dataset changes during training:
- Delete the `trainCache.t7` file in the `work` directory
- This cache contains metadata about the dataset and assumes it doesn't change

Sources: [docs/training-new-models.md:81-85](), [training/donkey.lua:20-63]()

## Conclusion

The OpenFace training process is designed to create highly discriminative face embeddings using triplet loss. The process requires significant computational resources but produces models capable of state-of-the-art face recognition performance. After training, the resulting models can be used for face verification, identification, and classification tasks.

---

# Page: Model Evaluation

# Model Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api-docs/conf.py](api-docs/conf.py)
- [batch-represent/batch-represent.lua](batch-represent/batch-represent.lua)
- [batch-represent/main.lua](batch-represent/main.lua)
- [batch-represent/opts.lua](batch-represent/opts.lua)
- [evaluation/lfw.py](evaluation/lfw.py)
- [openface/openface_server.lua](openface/openface_server.lua)
- [training/test.lua](training/test.lua)
- [util/profile-network.lua](util/profile-network.lua)

</details>



## Purpose and Scope

This document describes how to evaluate trained OpenFace face recognition models. The primary evaluation method uses the Labeled Faces in the Wild (LFW) dataset, which is a standard benchmark for face verification. Through model evaluation, you can measure your model's accuracy at determining whether two face images belong to the same person.

For information on training models, see [Training Process](#5.2), and for more advanced evaluation techniques, see [Extended Evaluation](#7.3).

## Evaluation Workflow

The OpenFace evaluation process consists of two main steps:

```mermaid
flowchart TD
    A["Trained Model (.t7)"] --> B["batch-represent/main.lua"]
    C["LFW Dataset"] --> B
    B --> D["Embeddings (reps.csv)"]
    B --> E["Labels (labels.csv)"]
    D --> F["evaluation/lfw.py"]
    E --> F
    G["LFW Pairs File"] --> F
    F --> H["Accuracy Metrics (accuracies.txt)"]
    F --> I["ROC Curve (roc.png)"]
```

1. **Generate embeddings**: Process the LFW dataset through your trained model to create face embeddings
2. **Evaluate performance**: Run the LFW verification experiment using these embeddings to measure accuracy and generate ROC curves

Sources: [batch-represent/main.lua](), [evaluation/lfw.py]()

## Generating Embeddings

The first step uses the `batch-represent` system to generate face embeddings from the LFW dataset.

### Command Usage

```bash
th batch-represent/main.lua \
  -model <path-to-model> \
  -data <path-to-lfw-dataset> \
  -outDir <output-directory> \
  -imgDim 96 \
  -batchSize 50 \
  [-cuda -device <gpu-id>]
```

Key parameters:

| Parameter | Description |
|-----------|-------------|
| `-model` | Path to the trained model (.t7 file) |
| `-data` | Path to the LFW dataset (aligned images) |
| `-outDir` | Directory to store the output files |
| `-imgDim` | Image dimension (96 for nn4 models) |
| `-batchSize` | Number of images to process at once |
| `-cuda` | (Optional) Use GPU acceleration |
| `-device` | (Optional) GPU device ID to use |

Output files:
- `reps.csv`: Contains the face embedding vectors
- `labels.csv`: Contains the corresponding image file paths

```mermaid
flowchart TD
    A["main.lua: Load model"] --> B["batch-represent.lua: batchRepresent()"]
    B --> C["Process dataset in batches"]
    C --> D["For each batch: model:forward(inputs)"]
    D --> E["Write embeddings to reps.csv"]
    D --> F["Write labels to labels.csv"]
    
    subgraph "Internal Processing"
    G["batchRepresent()"] --> H["repBatch()"]
    H --> I["model:forward(inputs)"]
    I --> J["repsCSV:write()"]
    end
```

Sources: [batch-represent/main.lua:33-42](), [batch-represent/batch-represent.lua:7-54](), [batch-represent/opts.lua:9-35]()

## LFW Evaluation

After generating embeddings, use `evaluation/lfw.py` to perform the verification evaluation.

### Command Usage

```bash
python evaluation/lfw.py <tag> <work-directory> [--lfwPairs <path-to-pairs-file>]
```

Parameters:

| Parameter | Description |
|-----------|-------------|
| `tag` | Label for the ROC curve (e.g., model name or version) |
| `work-directory` | Directory containing the embeddings from batch-represent |
| `--lfwPairs` | (Optional) Path to the LFW pairs file |

Output files:
- `accuracies.txt`: Accuracy for each fold and average accuracy
- `roc.png`: ROC curve comparing your model to other methods

```mermaid
flowchart TD
    A["main()"] --> B["loadPairs()"]
    B --> C["verifyExp()"]
    C --> D["findBestThreshold()"]
    C --> E["evalThresholdAccuracy()"]
    C --> F["writeROC()"]
    C --> G["Write accuracies.txt"]
    G --> H["plotVerifyExp()"]
    H --> I["plotOpenFaceROC()"]
    I --> J["getAUC()"]
    H --> K["Save roc.png"]
```

Sources: [evaluation/lfw.py:40-77](), [evaluation/lfw.py:80-88](), [evaluation/lfw.py:185-211](), [evaluation/lfw.py:254-310]()

## Evaluation Process Details

### 10-Fold Cross-Validation

The LFW evaluation uses 10-fold cross-validation on 6000 face pairs:

1. The 6000 pairs are split into 10 folds of 600 pairs each
2. For each fold:
   - Train on 9 folds to find the optimal distance threshold
   - Test on the remaining fold to measure accuracy
   - Generate ROC curve data for the test fold
3. Average accuracy across all folds is reported

### Distance Calculation and Verification

Face verification works by calculating the Euclidean distance between embeddings:

```mermaid
flowchart LR
    A["Face 1 Embedding"] --> C["Calculate Euclidean Distance"]
    B["Face 2 Embedding"] --> C
    C --> D["Compare to Threshold"]
    D --> E{"Distance < Threshold?"}
    E -->|"Yes"| F["Same Person"]
    E -->|"No"| G["Different Person"]
```

The code that implements this verification can be found in the `getDistances()` and `evalThresholdAccuracy()` functions:

```python
# Calculate distance between two face embeddings
diff = x1 - x2
dist = np.dot(diff.T, diff)  # Squared Euclidean distance

# Predict same person if distance is below threshold
predict_same = dist < threshold
```

Sources: [evaluation/lfw.py:147-166](), [evaluation/lfw.py:185-211]()

## Interpreting Results

### Accuracy Metrics

The `accuracies.txt` file contains:
- For each fold: fold number, best threshold, accuracy
- Average accuracy and standard deviation across all folds

Example:
```
fold, threshold, accuracy
0, 0.76, 0.97
1, 0.74, 0.96
...
avg, 0.9650 +/- 0.0112
```

### ROC Curve

The ROC curve plots the True Positive Rate (TPR) against the False Positive Rate (FPR) at various threshold settings:

- **True Positive Rate (TPR)**: Proportion of same-person pairs correctly identified 
- **False Positive Rate (FPR)**: Proportion of different-person pairs incorrectly identified as same
- **Area Under Curve (AUC)**: Overall performance measure (higher is better)

The `roc.png` file compares your model's performance against other face recognition systems including:
- Human performance
- DeepFace Ensemble
- OpenBR
- Eigenfaces

Sources: [evaluation/lfw.py:213-221](), [evaluation/lfw.py:254-310]()

## Automatic Evaluation During Training

During model training, the `training/test.lua` script automatically evaluates the model at each epoch:

```mermaid
flowchart TD
    A["test()"] --> B["Convert model to float format"]
    B --> C["Get latest model file"]
    C --> D["Run batch-represent on LFW dataset"]
    D --> E["Run lfw.py evaluation script"]
    E --> F["Extract accuracy from results"]
    F --> G["Log accuracy to test.log"]
```

This automated evaluation allows you to track model performance throughout the training process and identify the best-performing epoch.

Sources: [training/test.lua:24-64]()

## Troubleshooting

Common issues when running evaluations:

1. **Missing LFW pairs file**: Ensure the LFW pairs file is downloaded from `http://vis-www.cs.umass.edu/lfw/pairs.txt`
2. **GPU memory issues**: Reduce batch size with `-batchSize` if you encounter out-of-memory errors
3. **Path errors**: Verify that all paths to models and datasets are absolute or properly defined relative paths

If the evaluation produces unexpectedly low accuracy, check that:
- The face alignment was done correctly before generating embeddings
- The correct model is being used (nn4.small2.v1.t7 is recommended for beginners)
- The image dimension (-imgDim) matches what the model expects (96 for nn4 models)

Sources: [evaluation/lfw.py:54-63](), [batch-represent/opts.lua:9-35]()

---

# Page: Training Configuration

# Training Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [batch-represent/dataset.lua](batch-represent/dataset.lua)
- [training/attic/OpenFaceOptim.lua](training/attic/OpenFaceOptim.lua)
- [training/attic/model.lua](training/attic/model.lua)
- [training/attic/test-hardNeg.lua](training/attic/test-hardNeg.lua)
- [training/attic/test.lua](training/attic/test.lua)
- [training/attic/train.lua](training/attic/train.lua)
- [training/data.lua](training/data.lua)
- [training/dataset-issue-132.lua](training/dataset-issue-132.lua)
- [training/dataset.lua](training/dataset.lua)
- [training/donkey.lua](training/donkey.lua)
- [training/lfw-latest.sh](training/lfw-latest.sh)
- [training/main.lua](training/main.lua)
- [training/opts.lua](training/opts.lua)
- [training/plot-loss.py](training/plot-loss.py)

</details>



This page documents the configuration options for training OpenFace neural network models. It covers all the parameters and settings that can be adjusted to customize the training process, including dataset configuration, model parameters, hardware utilization, and learning parameters. For information about preparing data for training, see [Data Preparation](#5.1), or for details about the general training process, see [Training Process](#5.2).

## Overview of Training Configuration

The OpenFace training system uses a configuration mechanism that allows customization of all aspects of the training process. Configuration options are defined in the `opts.lua` file and processed by the main training script.

```mermaid
flowchart TD
    A["opts.lua Parse Function"] --> B["Configuration Object"]
    B --> C["main.lua Training Script"]
    
    subgraph "Configuration Categories"
        D["General Options"]
        E["Data Options"] 
        F["Training Options"]
        G["Model Options"]
    end
    
    B --- D
    B --- E
    B --- F
    B --- G
    
    C --> H["Training Process"]
    D --> H
    E --> H
    F --> H
    G --> H
```

Sources: [training/opts.lua:1-68](), [training/main.lua:1-51]()

## Configuration Structure

Configuration in OpenFace is managed through a Torch command-line options system. When running the training script, you can override default values by specifying parameters on the command line. If not specified, sensible defaults are used.

### Loading the Configuration

The training script loads the configuration as follows:

```mermaid
sequenceDiagram
    participant main as "main.lua"
    participant opts as "opts.lua"
    participant donkey as "donkey.lua"
    participant data as "data.lua"
    
    main->>opts: require 'paths'.dofile('opts.lua')
    opts->>main: return M (options module)
    main->>opts: opt = opts.parse(arg)
    opts->>main: return parsed options
    main->>main: Save options to 'opts.t7'
    main->>data: paths.dofile('data.lua')
    data->>donkey: paths.dofile('donkey.lua')
    donkey->>donkey: Apply loadSize and sampleSize from opt
    main->>main: Begin training with configuration
```

Sources: [training/main.lua:10-13](), [training/opts.lua:9-66](), [training/data.lua:15-38]()

## Configuration Categories

The configuration options are divided into four main categories:

### 1. General Options

These control overall training behavior, hardware utilization, and file paths.

| Option | Default | Description |
|--------|---------|-------------|
| `cache` | `./work` | Directory to cache experiments and data |
| `save` | Based on timestamp | Directory to save experiment results |
| `data` | `~/openface/data/casia-facescrub/dlib-affine-sz:96` | Home of dataset with images separated by identity |
| `manualSeed` | 2 | Random seed for reproducibility |
| `cuda` | true | Whether to use CUDA for training |
| `device` | 1 | CUDA device ID to use |
| `nGPU` | 1 | Number of GPUs to use |
| `cudnn` | true | Whether to convert the model to cudnn |
| `cudnn_bench` | false | Run cudnn benchmark to choose fastest algorithms |

Sources: [training/opts.lua:17-33]()

### 2. Data Options

These control how data is loaded and processed during training.

| Option | Default | Description |
|--------|---------|-------------|
| `nDonkeys` | 2 | Number of data loading threads ("donkeys") |

Sources: [training/opts.lua:35-36](), [training/data.lua:15-38]()

### 3. Training Options

These control the training process itself, including batch sizes, epochs, and evaluation.

| Option | Default | Description |
|--------|---------|-------------|
| `nEpochs` | 1000 | Maximum number of epochs to run |
| `epochSize` | 250 | Number of batches per epoch |
| `epochNumber` | 1 | Starting epoch number (useful for restarts) |
| `peoplePerBatch` | 15 | Number of people to sample in each mini-batch |
| `imagesPerPerson` | 20 | Number of images to sample per person in each mini-batch |
| `testing` | true | Whether to test with the LFW dataset |
| `testBatchSize` | 800 | Batch size for testing |
| `lfwDir` | `../data/lfw/aligned` | LFW aligned image directory for testing |

Sources: [training/opts.lua:38-47]()

### 4. Model Options

These configure the neural network model architecture and learning parameters.

| Option | Default | Description |
|--------|---------|-------------|
| `retrain` | `none` | Path to model to retrain with |
| `modelDef` | `../models/openface/nn4.def.lua` | Path to model definition file |
| `imgDim` | 96 | Input image dimension (nn2=224, nn4=96) |
| `embSize` | 128 | Size of face embedding vector from model |
| `alpha` | 0.2 | Margin in Triplet Loss function |

Sources: [training/opts.lua:49-54]()

## Configuration Workflow

The following diagram illustrates how configuration flows through the OpenFace training system:

```mermaid
graph TD
    A["Command Line Arguments"] --> B["opts.lua Parser"]
    B --> C["Configuration Object (opt)"]
    
    C --> D["Data Configuration"]
    C --> E["Model Configuration"]
    C --> F["Training Configuration"]
    C --> G["Hardware Configuration"]
    
    D --> H["dataset.lua\nData Loading"]
    E --> I["Model Definition\nNeural Network"]
    F --> J["train.lua\nTraining Process"]
    G --> K["CUDA/GPU Settings"]
    
    H --> L["People & Images Sampling"]
    I --> M["Network Architecture"]
    J --> N["Training Loop"]
    K --> O["Device Allocation"]
    
    L --> P["Training Data Batches"]
    M --> Q["Face Embedding Network"]
    N --> R["Triplet Loss Optimization"]
    
    P --> R
    Q --> R
    
    R --> S["Model Checkpoint\nSaved to opt.save"]
```

Sources: [training/opts.lua:1-68](), [training/main.lua:1-51](), [training/dataset.lua:427-458]()

## Key Configuration Parameters Explained

### Triplet Training Configuration

The OpenFace training uses triplet loss, which requires specific configuration for optimal performance. Here are the key parameters for configuring the triplet training:

```mermaid
graph LR
    subgraph "Triplet Batch Configuration"
        A["peoplePerBatch: 15"] --> B["15 unique identities"]
        C["imagesPerPerson: 20"] --> D["20 images per identity"]
        A --> E["300 total images per batch"]
        C --> E
    end
    
    subgraph "Triplet Formation"
        F["Anchor Image"] 
        G["Positive Image\n(Same Identity)"]
        H["Negative Image\n(Different Identity)"]
        F --> I["Triplet"]
        G --> I
        H --> I
    end
    
    subgraph "Loss Configuration"
        J["alpha: 0.2"] --> K["Margin in Triplet Loss"]
        K --> L["||f(a) - f(p)||² + α < ||f(a) - f(n)||²"]
    end
```

Sources: [training/opts.lua:43-44](), [training/opts.lua:54](), [training/dataset.lua:427-458]()

### Data Path Configuration

The data path configuration determines where the training system looks for training images:

```mermaid
graph TD
    A["data Parameter"] --> B["Root Directory"]
    B --> C["Identity Directories"]
    C --> D["Image Files"]
    
    E["e.g., ~/openface/data/casia-facescrub/dlib-affine-sz:96"] --> F["Root"]
    F --> G["Person_1/"]
    F --> H["Person_2/"]
    F --> I["..."]
    G --> J["img1.jpg, img2.jpg, ..."]
    H --> K["img1.jpg, img2.jpg, ..."]
```

The training system expects a specific directory structure where:
1. The root directory is specified by the `data` parameter
2. Inside this directory, each subdirectory represents a unique identity (person)
3. Each identity directory contains multiple images of that person

Sources: [training/opts.lua:22-27](), [training/dataset.lua:92-122]()

### GPU and Performance Configuration

OpenFace training can be configured to use one or more GPUs for accelerated training:

```mermaid
graph TD
    A["Hardware Configuration"] --> B["CUDA Parameters"]
    B --> C["cuda: true/false"]
    B --> D["device: GPU ID"]
    B --> E["nGPU: Number of GPUs"]
    
    A --> F["Performance Parameters"]
    F --> G["cudnn: true/false"]
    F --> H["cudnn_bench: true/false"]
    F --> I["nDonkeys: Data Loading Threads"]
```

The CUDA and performance parameters allow fine-tuning of hardware utilization:
- `cuda`: Enable/disable CUDA GPU acceleration
- `device`: Select which GPU to use (when multiple are available)
- `nGPU`: Number of GPUs to use for training
- `cudnn`: Use NVIDIA cuDNN library for faster neural network operations
- `cudnn_bench`: Run cuDNN benchmarks to choose optimal algorithms (increases memory usage)
- `nDonkeys`: Number of parallel data loading threads

Sources: [training/opts.lua:29-36](), [training/main.lua:15-18](), [training/data.lua:15-38]()

## Common Configuration Scenarios

### Basic Training Configuration

For basic training on a single GPU, the following configuration is recommended:

```bash
th main.lua \
  -data /path/to/aligned/images \
  -modelDef ../models/openface/nn4.def.lua \
  -peoplePerBatch 15 \
  -imagesPerPerson 20 \
  -epochSize 250 \
  -nEpochs 1000
```

### Transfer Learning Configuration

To continue training from a pre-trained model:

```bash
th main.lua \
  -data /path/to/aligned/images \
  -retrain /path/to/pretrained/model.t7 \
  -epochNumber <last_epoch_number> \
  -peoplePerBatch 15 \
  -imagesPerPerson 20
```

### Multi-GPU Configuration

For distributed training on multiple GPUs:

```bash
th main.lua \
  -data /path/to/aligned/images \
  -cuda true \
  -nGPU 2 \
  -nDonkeys 4 \
  -peoplePerBatch 30 \
  -imagesPerPerson 20
```

## Saving and Loading Configurations

The training script automatically saves the configuration used for training in the experiment directory:

```mermaid
sequenceDiagram
    participant main as "main.lua"
    participant file as "Filesystem"
    
    main->>file: torch.save(paths.concat(opt.save, 'opts.t7'), opt, 'ascii')
    Note over main,file: Configuration saved in ASCII format
    
    main->>file: Save model checkpoints with configuration information
    Note over main,file: Each model checkpoint references the configuration
```

This saved configuration can be loaded for continuing training or for reference when analyzing results.

Sources: [training/main.lua:20]()

## Monitoring Training Progress

The training progress can be monitored using the logs and plots generated during training:

```mermaid
graph TD
    A["Training with Configuration"] --> B["Log Files"]
    B --> C["train.log: Training Loss"]
    B --> D["test.log: Validation Results"]
    
    A --> E["Visualization Tools"]
    E --> F["plot-loss.py Script"]
    F --> G["Loss Curves"]
    F --> H["Accuracy Plots"]
```

The `plot-loss.py` script can be used to visualize the training progress:

```bash
./plot-loss.py /path/to/experiment/directory
```

This generates plots showing the triplet loss during training and the LFW accuracy during testing.

Sources: [training/plot-loss.py:1-89]()

## Relationship to Other Components

The training configuration directly affects several other components of the OpenFace system:

```mermaid
graph TD
    A["Training Configuration"] --> B["Data Preparation"]
    A --> C["Model Architecture"]
    A --> D["Evaluation Process"]
    
    B --> E["Image Alignment Parameters"]
    B --> F["Dataset Division"]
    
    C --> G["Neural Network Definition"]
    C --> H["Embedding Size"]
    
    D --> I["LFW Testing"]
    D --> J["Model Checkpoints"]
    
    I --> K["Accuracy Metrics"]
    J --> L["Final Model"]
```

The configuration ties together multiple aspects of the OpenFace system to ensure consistent training, evaluation, and model generation.

Sources: [training/main.lua:27-33](), [training/opts.lua:1-68]()

## Conclusion

The training configuration system in OpenFace provides a flexible and powerful way to customize the model training process. By adjusting the configuration parameters described in this document, you can control all aspects of training, from data loading to model architecture and optimization settings. 

For best results, it's recommended to:
1. Start with the default configuration values
2. Adjust the `peoplePerBatch` and `imagesPerPerson` parameters based on your GPU memory
3. Set appropriate paths for your dataset and model definition
4. Adjust the learning parameters as needed for your specific use case

With proper configuration, the OpenFace training system can produce high-quality face embedding models for a wide range of applications.

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [demos/sphere.py](demos/sphere.py)
- [docs/demo-4-sphere.md](docs/demo-4-sphere.md)
- [docs/models-and-accuracies.md](docs/models-and-accuracies.md)
- [images/examples/longoria-cooper.jpg](images/examples/longoria-cooper.jpg)
- [models/get-models.sh](models/get-models.sh)
- [run-tests.sh](run-tests.sh)
- [tests/__init__.py](tests/__init__.py)
- [tests/openface_api_tests.py](tests/openface_api_tests.py)
- [tests/openface_batch_represent_tests.py](tests/openface_batch_represent_tests.py)
- [tests/openface_demo_tests.py](tests/openface_demo_tests.py)
- [tests/openface_neural_net_training_tests.py](tests/openface_neural_net_training_tests.py)

</details>



This page provides a comprehensive overview of the development process, testing infrastructure, and continuous integration setup for the OpenFace library. For information about training the neural network models, see [Training](#5), and for evaluation of model performance, see [Model Evaluation](#5.3).

## Development Environment and Setup

OpenFace uses Docker containers to ensure consistent development and testing environments. This approach minimizes "works on my machine" issues and simplifies the setup process.

### Local Development Setup

Development for OpenFace can be performed directly on your system or within a Docker container. For Docker-based development, you can use the following steps:

```bash
# Pull the official OpenFace Docker image
docker pull bamos/openface

# Run the container with your local OpenFace directory mounted
docker run -v /path/to/your/openface:/root/src/openface -it bamos/openface /bin/bash
```

Sources: [.travis.yml:14-15]()

## Testing Infrastructure

OpenFace has a comprehensive testing suite built with Python's nose framework. The tests verify various components of the system, including the core API, batch processing, neural network training, and demo applications.

### Testing Architecture 

The following diagram illustrates the testing architecture and how different test components interact with the system:

```mermaid
flowchart TD
    subgraph "OpenFace Testing Suite"
        RT["run-tests.sh"] --> NT["nosetests-2.7"]
        NT --> TESTS
    end

    subgraph "TESTS"
        API["openface_api_tests.py"]
        DEMO["openface_demo_tests.py"]
        BATCH["openface_batch_represent_tests.py"]
        TRAIN["openface_neural_net_training_tests.py"]
    end

    subgraph "OpenFace Components"
        ALIGN["AlignDlib"]
        NN["TorchNeuralNet"]
        MODEL["Pre-trained Models"]
        DEMO_APP["Demo Applications"]
    end

    API --> ALIGN
    API --> NN
    DEMO --> DEMO_APP
    BATCH --> ALIGN
    BATCH --> NN
    TRAIN --> ALIGN
    TRAIN --> NN

    MODEL --> NN
```

Sources: [run-tests.sh:7](), [tests/openface_api_tests.py:28-43](), [tests/openface_demo_tests.py:27-31](), [tests/openface_batch_represent_tests.py:31-36](), [tests/openface_neural_net_training_tests.py:29-33]()

### Test Components

OpenFace's test suite is composed of the following key components:

| Test File | Purpose | Components Tested |
|-----------|---------|-------------------|
| `openface_api_tests.py` | Tests the core OpenFace API | AlignDlib, TorchNeuralNet |
| `openface_demo_tests.py` | Tests demo applications | compare.py, classifier.py |
| `openface_batch_represent_tests.py` | Tests batch processing of images | align-dlib.py, batch-represent |
| `openface_neural_net_training_tests.py` | Tests neural network training | Training pipeline |

#### API Tests

API tests verify the core functionality of OpenFace, including face detection, alignment, and neural network embedding generation.

```python
# Example test verifying face detection and neural network processing
def test_pipeline():
    # Load image, detect face, align, and generate embedding
    # Verify expected outputs at each stage
```

Sources: [tests/openface_api_tests.py:46-69]()

#### Demo Tests

Demo tests verify that the demonstration applications work correctly, testing both the compare and classifier functionality.

```python
# Example test for the compare demo
def test_compare_demo():
    # Run compare.py on two images of the same person
    # Verify similarity score is within expected range
```

Sources: [tests/openface_demo_tests.py:31-40](), [tests/openface_demo_tests.py:42-52]()

#### Batch Representation Tests

These tests verify the pipeline for processing batches of images, including alignment and embedding generation.

```python
# Example batch representation test
def test_batch_represent():
    # Align a batch of images
    # Generate embeddings for the aligned images
    # Verify embeddings have expected properties
```

Sources: [tests/openface_batch_represent_tests.py:38-92]()

#### Neural Network Training Tests

These tests verify the neural network training pipeline, ensuring the training process works correctly and produces models with reasonable performance.

```python
# Example neural network training test
def test_dnn_training():
    # Align images for training
    # Train a network for a small number of epochs
    # Verify training loss decreases
```

Sources: [tests/openface_neural_net_training_tests.py:36-86]()

### Running Tests Locally

To run the OpenFace tests locally:

```bash
# From the root directory of the OpenFace repository
./run-tests.sh
```

This script uses `nosetests-2.7` to run all tests in the `tests` directory.

Sources: [run-tests.sh:1-7]()

## Continuous Integration/Deployment Pipeline

OpenFace uses Travis CI for continuous integration, automatically running tests on each commit to verify that changes don't break existing functionality.

### CI/CD Workflow

The following diagram illustrates the CI/CD workflow:

```mermaid
flowchart TD
    subgraph "GitHub"
        COMMIT["Commit to Repository"]
    end

    subgraph "Travis CI"
        SETUP["Setup Environment"]
        DOCKER["Pull Docker Image"]
        MODELS["Download Models"]
        TESTS["Run Tests"]
        REPORT["Generate Report"]
    end

    COMMIT --> SETUP
    SETUP --> DOCKER
    DOCKER --> MODELS
    MODELS --> TESTS
    TESTS --> REPORT

    MODELS --> |"get-models.sh"| GM_DLIB["Download dlib models"]
    MODELS --> |"get-models.sh"| GM_OF["Download OpenFace models"]
    MODELS --> |"download-lfw-subset.sh"| LFW["Download LFW subset"]
    MODELS --> |"Download"| NN4["nn4.v1.t7 model"]
```

Sources: [.travis.yml:16-30]()

### Travis CI Configuration

The Travis CI configuration specifies a Docker-based testing environment:

1. Pull the `bamos/openface` Docker image
2. Mount the OpenFace repository inside the container
3. Download required models using `get-models.sh`
4. Download the LFW subset dataset
5. Also download the `nn4.v1.t7` model specifically for tests
6. Install OpenFace
7. Run the tests using `run-tests.sh`

Sources: [.travis.yml:20-30]()

## Model Management

OpenFace relies on pre-trained models for face detection, landmark detection, and face recognition. The model management system handles downloading and verifying these models.

### Model Download Process

The following diagram illustrates the model download process:

```mermaid
flowchart TD
    START["get-models.sh"] --> CHECK_DLIB["Check for dlib models"]
    CHECK_DLIB -->|"Not found"| DL_DLIB["Download dlib models"]
    DL_DLIB --> VERIFY_DLIB["Verify checksums"]
    CHECK_DLIB -->|"Found"| CHECK_OF["Check for OpenFace models"]
    VERIFY_DLIB --> CHECK_OF

    CHECK_OF -->|"Not found"| DL_OF["Download OpenFace models"]
    DL_OF --> VERIFY_OF["Verify checksums"]
    CHECK_OF -->|"Found"| VERIFY_OF
    
    VERIFY_OF --> END["Complete"]
```

Sources: [models/get-models.sh:20-128]()

### Model Verification

The `get-models.sh` script verifies the integrity of downloaded models by checking their MD5 checksums:

| Model | MD5 Checksum |
|-------|--------------|
| shape_predictor_68_face_landmarks.dat | 73fde5e05226548677a050913eed4e04 |
| mmod_human_face_detector.dat | 8d2d36a0ab9adb57f4a866252fd9f047 |
| celeb-classifier.nn4.small2.v1.pkl | 199a2c0d32fd0f22f14ad2d248280475 |
| nn4.small2.v1.t7 | c95bfd8cc1adf05210e979ff623013b6 |
| nn4.small2.v1.pt | 8de23b5e35e49df171175d28847c67c4 |

Sources: [models/get-models.sh:80-128]()

## Model Conversion

OpenFace supports both Torch7 (`.t7`) and PyTorch (`.pt`) model formats. The repository includes pre-converted models for both frameworks. For development or custom models, conversion between formats may be necessary.

### Testing with Different Model Formats

The testing suite can verify functionality with both Torch and PyTorch model formats. For the core functionality tests, the Torch model format (`.t7`) is used:

```python
model = os.path.join(openfaceModelDir, 'nn4.small2.v1.t7')
imgDim = 96
```

Sources: [tests/openface_api_tests.py:39-40]()

### Model Formats and Performance

OpenFace provides models in both formats to support different deployment scenarios. The performance across model formats is tested and documented in the models and accuracies documentation.

| Model Format | Framework Support | Use Case |
|--------------|-------------------|----------|
| `.t7` | Torch7 | Legacy deployments, Lua-based applications |
| `.pt` | PyTorch | Modern deployments, Python-based applications |

Sources: [docs/models-and-accuracies.md:40-44]()

## Additional Development Tools

### Demo Visualization Tools

OpenFace includes development tools for visualizing model performance and embeddings. For example, the `sphere.py` demo application provides a real-time visualization of face embeddings in a three-dimensional space:

```python
def projectC(x, y, z):
    # Project 3D coordinates to 2D for visualization
    # ...
```

This tool is useful for developing and debugging the embedding functionality.

Sources: [demos/sphere.py:74-93](), [docs/demo-4-sphere.md:32-72]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [Dockerfile](Dockerfile)
- [conversion/convert_to_pytorch.py](conversion/convert_to_pytorch.py)
- [demos/sphere.py](demos/sphere.py)
- [docs/demo-4-sphere.md](docs/demo-4-sphere.md)
- [docs/models-and-accuracies.md](docs/models-and-accuracies.md)
- [models/get-models.sh](models/get-models.sh)
- [opencv-dlib-torch.Dockerfile](opencv-dlib-torch.Dockerfile)
- [tests/__init__.py](tests/__init__.py)

</details>



## Purpose and Scope

This page documents the Continuous Integration and Continuous Deployment (CI/CD) pipeline used by the OpenFace project. It explains how automated testing, model verification, and deployment preparation are managed using Travis CI and Docker. For information about the testing suite itself, see [Testing Suite](#6.2).

## Overview of the CI/CD Infrastructure

OpenFace uses Travis CI as its primary continuous integration platform. The pipeline automatically verifies code changes, downloads required models, and runs tests to ensure the system's integrity before deployment.

```mermaid
flowchart TD
    A["GitHub Repository"] --> B["Travis CI"]
    B --> C["Docker Container"]
    C --> D1["Model Download"]
    C --> D2["Package Installation"]
    C --> D3["Test Execution"]
    D1 --> E["Verification"]
    D2 --> E
    D3 --> E
    E --> F["Deployment Preparation"]
    
    subgraph "Verification Steps"
        D1
        D2
        D3
    end
```

Sources: [.travis.yml](), [Dockerfile]()

## Travis CI Configuration

The Travis CI configuration defines the build environment and execution steps for the continuous integration process.

```mermaid
flowchart TD
    A["Travis CI Job"] --> B["Docker Service"]
    B --> C["Pull OpenFace Image"]
    C --> D["Run Docker Container"]
    D --> E["Mount Source Code"]
    E --> F["Execute Build Script"]
    F --> G1["Download Models"]
    F --> G2["Download LFW Subset"]
    F --> G3["Install Package"]
    F --> G4["Run Tests"]
    
    subgraph "Core Build Steps"
        G1
        G2
        G3
        G4
    end
```

The Travis CI pipeline is configured in [.travis.yml:1-30](). Key elements include:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `sudo` | requires | Provides elevated permissions |
| `services` | docker | Uses Docker containerization |
| `language` | python | Sets base language environment |
| `python` | 2.7 | Specifies Python version |

The build process:

1. Pulls the `bamos/openface` Docker image
2. Mounts the repository code into the container
3. Activates the Torch environment
4. Downloads required models and data
5. Installs the OpenFace package
6. Runs the test suite

Sources: [.travis.yml:1-30]()

## Model Download and Verification

A critical part of the CI/CD pipeline is downloading and verifying the required models before testing.

```mermaid
flowchart TD
    A["get-models.sh"] --> B1["Download dlib Face Landmark Model"]
    A --> B2["Download dlib Face Detector Model"]
    A --> B3["Download OpenFace Neural Network Models"]
    B1 --> C["MD5 Checksum Verification"]
    B2 --> C
    B3 --> C
    C --> D["Models Ready for Testing"]
```

The model download script [models/get-models.sh]() handles:

1. Downloading dlib's face landmarks model (`shape_predictor_68_face_landmarks.dat`)
2. Downloading dlib's face detector model (`mmod_human_face_detector.dat`)
3. Downloading OpenFace neural network models (including `nn4.small2.v1.pt` and `nn4.small2.v1.t7`)
4. Verifying checksums of all downloaded models to ensure integrity

This step ensures that all tests run against verified models, preventing issues caused by corrupted or incomplete model files.

Sources: [models/get-models.sh:1-128](), [.travis.yml:25-28]()

## Docker Environments

The OpenFace CI/CD pipeline relies heavily on Docker for consistent testing and deployment environments.

```mermaid
flowchart TD
    A["Docker Environments"] --> B1["Modern Environment"]
    A --> B2["Legacy Environment"]
    
    B1 --> C1["CUDA/CUDNN Base"]
    B1 --> C2["Python 3 Environment"]
    B1 --> C3["Model Download"]
    
    B2 --> D1["Ubuntu 14.04 Base"]
    B2 --> D2["OpenCV 2.4.11"]
    B2 --> D3["dlib 19.0"]
    B2 --> D4["Torch"]
    
    C1 --> E["Test/Deployment Ready Container"]
    C2 --> E
    C3 --> E
    
    D1 --> F["Legacy Container"]
    D2 --> F
    D3 --> F
    D4 --> F
```

The project maintains two primary Docker environments:

1. **Modern Environment** ([Dockerfile]()):
   - Based on NVIDIA CUDA 11.8 with cuDNN8
   - Uses Python 3
   - Automatically downloads models as part of the build
   - Exposes ports 8000 and 9000 for web services

2. **Legacy Environment** ([opencv-dlib-torch.Dockerfile]()):
   - Based on Ubuntu 14.04
   - Includes OpenCV 2.4.11, dlib 19.0, and Torch
   - Designed for backwards compatibility

The CI pipeline primarily uses the modern environment for testing, while both environments are available for deployment.

Sources: [Dockerfile:1-43](), [opencv-dlib-torch.Dockerfile:1-84](), [.travis.yml:14-30]()

## Build and Test Process

During the CI pipeline execution, the following steps are performed in the Docker container:

```mermaid
sequenceDiagram
    participant GitHub as "GitHub Repository"
    participant Travis as "Travis CI"
    participant Docker as "Docker Container"
    participant Models as "Model Storage"
    participant Tests as "Test Suite"
    
    GitHub->>Travis: Push Code Changes
    Travis->>Docker: Pull bamos/openface
    Travis->>Docker: Mount Repository Code
    Docker->>Models: Download Models
    Docker->>Docker: Install Package
    Docker->>Tests: Run Test Suite
    Tests->>Travis: Return Test Results
    Travis->>GitHub: Update Build Status
```

The build script executes the following operations:

1. Activates the Torch environment
2. Downloads required models using `get-models.sh`
3. Downloads a subset of the LFW dataset for testing
4. Downloads a specific neural network model (`nn4.v1.t7`)
5. Installs the OpenFace package
6. Runs the test suite (`run-tests.sh`)

Sources: [.travis.yml:20-30](), [models/get-models.sh:1-128]()

## Model Conversion Pipeline

Part of the CI/CD system includes tools for converting models between different formats to ensure compatibility across platforms.

```mermaid
flowchart LR
    A["Torch Models (.t7)"] --> B["Model Conversion"]
    B --> C["PyTorch Models (.pt)"]
    
    subgraph "Conversion Process"
        D["Load Lua Torch Model"]
        E["Extract Weights"]
        F["Transfer to PyTorch Layers"]
        G["Verify Output Consistency"]
        H["Save PyTorch Model"]
        
        D --> E --> F --> G --> H
    end
    
    B --- D
```

The model conversion process is handled by [conversion/convert_to_pytorch.py](), which:

1. Loads weights from the Lua Torch model (`.t7` format)
2. Constructs a corresponding PyTorch model
3. Transfers parameters for each layer (convolution, batch normalization, inception modules)
4. Verifies that the converted model produces the same output as the original
5. Saves the converted model in PyTorch format (`.pt`)

This enables compatibility with modern PyTorch-based applications while maintaining backward compatibility with Torch-based implementations.

Sources: [conversion/convert_to_pytorch.py:1-121]()

## Deployment Artifacts

The CI/CD pipeline produces several deployment-ready artifacts:

| Artifact | Description | Location |
|----------|-------------|----------|
| Docker Images | Containerized environments with all dependencies | Docker Hub |
| Python Package | Installable package for Python applications | Repository root |
| Verified Models | Pre-trained neural network and detector models | `models/` directory |

The automated pipeline ensures that these artifacts are consistently tested and verified before they are made available for deployment.

Sources: [Dockerfile:31-42](), [.travis.yml:29]()

## CI/CD Pipeline Exclusions

The `.gitignore` file defines which artifacts are excluded from version control but may be generated during the CI/CD process:

- Model files (`.t7`, `.pt`, `.pkl`, `.dat`)
- Build directories (`build/`, `_build/`, `dist/`)
- Python cache files (`.pyc`)
- Generated data and evaluation results

These exclusions ensure that large binary files and generated artifacts don't bloat the repository while still being accessible through the model download scripts during CI/CD execution.

Sources: [.gitignore:1-35]()

## Best Practices for Developers

When working with the OpenFace CI/CD pipeline:

1. Run the model download script locally before testing to ensure you have the required models
2. Use Docker for local development to ensure consistency with the CI environment
3. Verify that your changes pass local tests before pushing to trigger the CI pipeline
4. Check the Travis CI build status after pushing changes
5. When adding new models, update the `get-models.sh` script with the appropriate URLs and checksums

Sources: [models/get-models.sh:1-128](), [.travis.yml:1-30]()

---

# Page: Testing Suite

# Testing Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/examples/longoria-cooper.jpg](images/examples/longoria-cooper.jpg)
- [run-tests.sh](run-tests.sh)
- [tests/openface_api_tests.py](tests/openface_api_tests.py)
- [tests/openface_batch_represent_tests.py](tests/openface_batch_represent_tests.py)
- [tests/openface_demo_tests.py](tests/openface_demo_tests.py)
- [tests/openface_neural_net_training_tests.py](tests/openface_neural_net_training_tests.py)

</details>



## Purpose and Scope

The OpenFace Testing Suite provides a comprehensive framework for verifying the functionality, accuracy, and reliability of the OpenFace face recognition system. This document covers the structure and components of the testing suite, the types of tests included, and how to run them. The testing suite ensures that OpenFace's core components function correctly across releases and code changes.

For information about the CI/CD pipeline that uses these tests, see [CI/CD Pipeline](#6.1).

Sources: [run-tests.sh:1-7]()

## Testing Suite Overview

The OpenFace testing suite consists of several test modules that verify different aspects of the system. Each test module focuses on a specific functional area of OpenFace, ensuring comprehensive test coverage across the entire system.

```mermaid
flowchart TD
    subgraph "OpenFace Testing Suite"
        A["run-tests.sh"] --> B["openface_api_tests.py"]
        A --> C["openface_batch_represent_tests.py"]
        A --> D["openface_demo_tests.py"]
        A --> E["openface_neural_net_training_tests.py"]
        
        B --> B1["test_pipeline()"]
        
        C --> C1["test_batch_represent()"]
        
        D --> D1["test_compare_demo()"]
        D --> D2["test_classification_demo_pretrained()"]
        D --> D3["test_classification_demo_pretrained_multi()"]
        D --> D4["test_classification_demo_training()"]
        
        E --> E1["test_dnn_training()"]
    end
```

**Diagram: OpenFace Testing Suite Structure**

The testing suite is executed using `nosetests`, a Python testing framework that automatically discovers and runs test functions.

Sources: [run-tests.sh:7](), [tests/openface_api_tests.py:46-69](), [tests/openface_batch_represent_tests.py:38-92](), [tests/openface_demo_tests.py:31-123](), [tests/openface_neural_net_training_tests.py:36-86]()

## Test Modules

### API Tests

The API tests verify the core functionality of the OpenFace library, focusing on the face detection, alignment, and representation pipeline.

```mermaid
sequenceDiagram
    participant "test_pipeline()" as TP
    participant "AlignDlib" as AD
    participant "TorchNeuralNet" as TNN
    
    TP->>TP: Load test image
    TP->>AD: getLargestFaceBoundingBox()
    AD-->>TP: Return bounding box
    TP->>TP: Verify bounding box coordinates
    TP->>AD: align()
    AD-->>TP: Return aligned face
    TP->>TNN: forward()
    TNN-->>TP: Return face embedding
    TP->>TP: Verify embedding with cosine distance
```

**Diagram: API Test Workflow**

The API test module (`openface_api_tests.py`) tests:
- Face detection using `AlignDlib.getLargestFaceBoundingBox()`
- Face alignment using `AlignDlib.align()`
- Face embedding generation using `TorchNeuralNet.forward()`
- Verification of expected results through coordinate checks and cosine distance calculations

Example assertion from API tests:
```python
# Verify bounding box coordinates
assert bb.left() == 341
assert bb.right() == 1006
assert bb.top() == 193
assert bb.bottom() == 859

# Verify embedding's cosine distance
assert np.isclose(cosDist, 0.938840385931)
```

Sources: [tests/openface_api_tests.py:46-69]()

### Batch Representation Tests

The batch representation tests verify OpenFace's ability to process multiple images and generate face embeddings in batch mode.

```mermaid
flowchart TD
    subgraph "test_batch_represent()"
        A["Load LFW subset"] --> B["Align faces using align-dlib.py"]
        B --> C["Generate embeddings using batch-represent"]
        C --> D["Load labels and embeddings"]
        D --> E["Extract Brody embeddings"]
        E --> F["Compute cosine distance"]
        F --> G["Verify distance is close to expected value"]
    end
```

**Diagram: Batch Representation Test Workflow**

The batch representation test module (`openface_batch_represent_tests.py`) tests:
- Face alignment preprocessing
- Batch generation of face embeddings
- Verification of embedding quality through distance metrics

This test ensures that the batch processing capabilities of OpenFace produce consistent and accurate results.

Sources: [tests/openface_batch_represent_tests.py:38-92]()

### Demo Application Tests

The demo application tests verify the functionality of the demonstration applications included with OpenFace.

```mermaid
flowchart TD
    subgraph "Demo Tests"
        A["test_compare_demo()"] --> A1["Run compare.py on Lennon images"]
        A1 --> A2["Verify similarity score"]
        
        B["test_classification_demo_pretrained()"] --> B1["Run classifier.py infer on Carell image"]
        B1 --> B2["Verify classification result"]
        
        C["test_classification_demo_pretrained_multi()"] --> C1["Run classifier.py infer --multi on multi-face image"]
        C1 --> C2["Verify multiple face classifications"]
        
        D["test_classification_demo_training()"] --> D1["Align LFW subset images"]
        D1 --> D2["Generate representations"]
        D2 --> D3["Train classifier"]
        D3 --> D4["Test classifier on new image"]
        D4 --> D5["Verify classification confidence"]
    end
```

**Diagram: Demo Application Test Workflows**

The demo application test module (`openface_demo_tests.py`) tests:
- Face comparison functionality (`compare.py`)
- Pre-trained classifier functionality (`classifier.py infer`)
- Multi-face classification functionality (`classifier.py infer --multi`)
- Classifier training and evaluation (`classifier.py train`)

These tests ensure that the demo applications function correctly and produce expected results.

Sources: [tests/openface_demo_tests.py:31-123]()

### Neural Network Training Tests

The neural network training tests verify OpenFace's model training functionality.

```mermaid
sequenceDiagram
    participant "test_dnn_training()" as TD
    participant "align-dlib.py" as AD
    participant "Torch Training" as TT
    
    TD->>TD: Verify LFW subset exists
    TD->>TD: Create temp directories
    TD->>AD: Align faces
    AD-->>TD: Return aligned faces
    TD->>TT: Train network (main.lua)
    TT-->>TD: Return training results
    TD->>TD: Load and analyze training loss
    TD->>TD: Verify training loss < 0.3
```

**Diagram: Neural Network Training Test Workflow**

The neural network training test module (`openface_neural_net_training_tests.py`) tests:
- Data preparation through face alignment
- Neural network training functionality
- Training convergence and loss metrics

This test ensures that OpenFace's model training pipeline functions correctly and produces models that meet minimum quality standards.

Sources: [tests/openface_neural_net_training_tests.py:36-86]()

## Test Data

The testing suite uses several data sources:

| Data Source | Description | Used In |
|-------------|-------------|---------|
| `images/examples` | Example images for basic testing | API tests, Demo tests |
| `data/lfw-subset` | Subset of Labeled Faces in the Wild dataset | Batch representation tests, NN training tests, Classifier training tests |
| Pre-trained models | Models included with OpenFace | API tests, Demo tests |

The LFW subset data can be downloaded using the script `./data/download-lfw-subset.sh`.

Sources: [tests/openface_api_tests.py:34-35](), [tests/openface_batch_represent_tests.py:34-35](), [tests/openface_demo_tests.py:27-28](), [tests/openface_neural_net_training_tests.py:32-33]()

## Test Execution

### Running All Tests

To run the complete test suite, execute the following command from the OpenFace root directory:

```bash
./run-tests.sh
```

This script uses `nosetests-2.7` to discover and run all test functions in the `tests` directory.

Sources: [run-tests.sh:1-7]()

### Running Individual Tests

Individual test modules can be run using nose directly:

```bash
nosetests-2.7 -v tests/openface_api_tests.py
```

To run a specific test function:

```bash
nosetests-2.7 -v tests/openface_demo_tests.py:test_compare_demo
```

## Test Implementation Details

### Test Assertions

The testing suite uses standard Python assertion statements to verify expected results. Common assertion patterns include:

1. Verifying exact values (coordinates, return codes):
   ```python
   assert bb.left() == 341
   assert p.returncode == 0
   ```

2. Verifying approximate values (distances, scores):
   ```python
   assert np.isclose(cosDist, 0.938840385931)
   assert np.isclose(cosDist, 0.1568, atol=1e-4)
   ```

3. Verifying string patterns:
   ```python
   assert '0.763' in out
   assert 'Predict SteveCarell with 0.97 confidence.' in out
   ```

Sources: [tests/openface_api_tests.py:57-60](), [tests/openface_batch_represent_tests.py:90](), [tests/openface_demo_tests.py:39](), [tests/openface_demo_tests.py:52]()

### Test Environment Management

The tests use temporary directories to avoid affecting the file system permanently:

```python
workDir = tempfile.mkdtemp(prefix='OpenFaceCls-')
# ... perform test operations ...
shutil.rmtree(workDir)  # Clean up
```

This approach ensures tests can be run repeatedly without manual cleanup.

Sources: [tests/openface_batch_represent_tests.py:42](), [tests/openface_batch_represent_tests.py:92](), [tests/openface_demo_tests.py:72](), [tests/openface_demo_tests.py:123](), [tests/openface_neural_net_training_tests.py:40](), [tests/openface_neural_net_training_tests.py:85-86]()

## Code-to-Test Mapping

```mermaid
flowchart TD
    subgraph "OpenFace System"
        A["AlignDlib"] --> B["Face Detection/Alignment"]
        C["TorchNeuralNet"] --> D["Face Embedding Generation"]
        E["Training System"] --> F["Model Training"]
        G["Demo Applications"] --> H["Face Comparison/Classification"]
    end
    
    subgraph "Testing Suite"
        I["openface_api_tests.py"] --> A & C
        J["openface_batch_represent_tests.py"] --> B & D
        K["openface_neural_net_training_tests.py"] --> E
        L["openface_demo_tests.py"] --> G
    end
```

**Diagram: Mapping Between OpenFace Components and Tests**

This diagram shows how each test module maps to specific components of the OpenFace system, ensuring comprehensive test coverage.

Sources: [tests/openface_api_tests.py:42-43](), [tests/openface_batch_represent_tests.py:62-64](), [tests/openface_neural_net_training_tests.py:61-73](), [tests/openface_demo_tests.py:32-34]()

## Test Coverage Areas

The OpenFace testing suite provides coverage across the following system aspects:

1. **Core API Functionality**
   - Face detection
   - Face alignment
   - Face embedding generation

2. **Batch Processing**
   - Multiple face processing
   - Embedding generation for datasets

3. **Model Training**
   - Neural network training convergence
   - Training parameter validation

4. **Application Functionality**
   - Face comparison
   - Face classification (single and multiple faces)
   - Classifier training and evaluation

5. **Integration**
   - End-to-end pipeline testing
   - Cross-component functionality

Sources: [tests/openface_api_tests.py](), [tests/openface_batch_represent_tests.py](), [tests/openface_neural_net_training_tests.py](), [tests/openface_demo_tests.py]()

## Conclusion

The OpenFace testing suite provides comprehensive validation of the system's functionality across all major components. By running these tests regularly, developers can ensure that changes to the codebase do not unintentionally break existing functionality. The tests also serve as practical examples of how to use the various components of OpenFace.

For information about contributing new tests or extending the existing test suite, see [Development and Testing](#6).

---

# Page: Model Conversion

# Model Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [conversion/convert_to_pytorch.py](conversion/convert_to_pytorch.py)
- [opencv-dlib-torch.Dockerfile](opencv-dlib-torch.Dockerfile)

</details>



## Purpose and Scope

This document explains the process of converting pre-trained neural network models between different formats in OpenFace. Specifically, it covers the conversion of face recognition models from Lua Torch (`.t7` files) to PyTorch (`.pt` files), enabling compatibility with modern deep learning frameworks while maintaining the same neural network architecture and performance.

For information about the neural network architecture used in these models, see [Neural Network and Face Embeddings](#3.2). For details on training these models, see [Training Process](#5.2).

## Overview of Model Formats

OpenFace supports multiple deep learning framework formats for its neural network model:

1. **Lua Torch Format** (`.t7` files) - The original format used in early versions of OpenFace
2. **PyTorch Format** (`.pt` files) - The modern format supported in recent versions

```mermaid
flowchart LR
    A["Lua Torch Model (.t7)"] --> |"convert_to_pytorch.py"| B["PyTorch Model (.pt)"]
    B --> C["Face Recognition Applications"]
    
    subgraph "Model Usage"
        C
    end
```

Sources: [conversion/convert_to_pytorch.py:1-121](), [.gitignore:29-31]()

## Conversion Process

The conversion process involves mapping each layer and its parameters from the Lua Torch model to the corresponding layers in the PyTorch implementation. The model architecture remains identical, ensuring that the converted model produces the same outputs for the same inputs.

### Model Conversion Workflow

```mermaid
flowchart TD
    A["Load Lua Torch Model (.t7)"] --> B["Initialize PyTorch Model"]
    B --> C["Copy Layer Parameters"]
    C --> D["Validate Conversion"]
    D --> E["Save PyTorch Model (.pt)"]
    
    subgraph "Parameter Copying"
        F["Copy Convolutional Layers"] 
        G["Copy Batch Normalization Layers"]
        H["Copy Inception Module Layers"]
        I["Copy Linear Layers"]
    end
    
    C --> F
    C --> G
    C --> H
    C --> I
```

Sources: [conversion/convert_to_pytorch.py:51-120]()

## Technical Implementation

The conversion script works by:

1. Loading the original Lua Torch model using the `torchfile` library
2. Instantiating the PyTorch model from the OpenFace codebase
3. Copying weights and biases from each layer of the Torch model to the corresponding layer in the PyTorch model
4. Validating the conversion by comparing outputs on a test input
5. Saving the converted model as a PyTorch state dictionary

### Layer Mapping Details

The conversion handles several types of neural network layers:

| Layer Type | Parameters Copied | Function Used |
|------------|-------------------|---------------|
| Convolutional | Weights, Biases | `copy_conv_layer_params` |
| Batch Normalization | Weights, Biases, Running Mean, Running Variance | `copy_bn_layer_params` |
| Inception Modules | Multiple conv and bn layers | `copy_inception_params` |
| Linear | Weights, Biases | Direct copy |

Sources: [conversion/convert_to_pytorch.py:24-48]()

### Model Architecture Diagram

```mermaid
flowchart TB
    Input["Input Image (96x96x3)"] --> Conv1["conv1"]
    Conv1 --> BN1["bn1"]
    BN1 --> Pool1["maxpool1"]
    Pool1 --> Conv2["conv2"]
    Conv2 --> BN2["bn2"]
    BN2 --> Conv3["conv3"]
    Conv3 --> BN3["bn3"]
    BN3 --> Pool3["maxpool3"]
    
    Pool3 --> Incept3a["incept3a"]
    Incept3a --> Incept3b["incept3b"]
    Incept3b --> Incept3c["incept3c"]
    Incept3c --> Pool3c["maxpool3c"]
    
    Pool3c --> Incept4a["incept4a"]
    Incept4a --> Incept4e["incept4e"]
    Incept4e --> Pool4e["maxpool4e"]
    
    Pool4e --> Incept5a["incept5a"]
    Incept5a --> Incept5b["incept5b"]
    Incept5b --> Pool5b["avgpool5b"]
    
    Pool5b --> LN["ln (Linear)"]
    LN --> Output["Face Embedding (128-d)"]
```

Sources: [conversion/convert_to_pytorch.py:60-103]()

## Using the Conversion Utility

To convert a Lua Torch model to PyTorch format:

1. Ensure you have the required libraries installed (PyTorch, numpy, torchfile)
2. Place the Lua Torch model (e.g., `nn4.small2.v1.resaved.t7`) in the working directory
3. Run the conversion script: `python3 conversion/convert_to_pytorch.py`
4. The converted PyTorch model will be saved as `nn4.small2.v1.pt`

### Validating the Conversion

The conversion script automatically validates the conversion by:

1. Creating a tensor of ones with shape (1, 3, 96, 96)
2. Running a forward pass through both the original and converted models
3. Comparing the outputs to ensure they are numerically close (using numpy's `assert_allclose`)

```mermaid
flowchart LR
    A["Input Tensor\n(1x3x96x96)"] --> B["Lua Torch Model"]
    A --> C["PyTorch Model"]
    B --> D["Lua Output (.t7)"]
    C --> E["PyTorch Output"]
    D --> F["Assert Similarity"]
    E --> F
```

Sources: [conversion/convert_to_pytorch.py:105-116]()

## Model File Locations

The model files are not included in the repository due to their size, as indicated by the `.gitignore` file. They need to be downloaded separately or generated through the training and conversion process.

| Model Type | File Extension | Ignored in Git | Notes |
|------------|----------------|----------------|-------|
| Lua Torch | `.t7` | Yes | Original format |
| PyTorch | `.pt` | Yes | Modern format |
| Pickle | `.pkl` | Yes | Used for classifier models |

Sources: [.gitignore:29-31]()

## Docker Environment Support

The Docker environment provided with OpenFace supports both Lua Torch and PyTorch, allowing model conversion to take place within the containerized environment.

Sources: [Dockerfile:1-43](), [opencv-dlib-torch.Dockerfile:1-85]()

## Best Practices

1. **Always validate the conversion** by comparing outputs from both models using the same input
2. **Keep both model formats** when possible for backward compatibility
3. **Document model versions** clearly to avoid confusion between different converted models

## Related Documentation

* For details on model training and data preparation, see [Training Process](#5.2)
* For information about using models in applications, see [Face Classification and Comparison](#3.3)
* For performance optimization of model inference, see [Performance Optimization](#7.1)

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/faq.md](docs/faq.md)
- [evaluation/classification.nn4.small2.v1/accuracies.png](evaluation/classification.nn4.small2.v1/accuracies.png)
- [evaluation/classification.nn4.small2.v1/predictTimes.png](evaluation/classification.nn4.small2.v1/predictTimes.png)
- [evaluation/classification.nn4.small2.v1/trainTimes.png](evaluation/classification.nn4.small2.v1/trainTimes.png)
- [evaluation/lfw-classification.py](evaluation/lfw-classification.py)
- [images/performance.png](images/performance.png)

</details>



This page covers advanced techniques, optimizations, and customization strategies for OpenFace. It is intended for users who are already familiar with the basic operation of OpenFace and want to further enhance its performance, extend its functionality, or perform more sophisticated evaluations.

For installation and setup information, see [Installation and Setup](#2). For information about the core components, see [Core Components](#3).

## 7.1 Performance Optimization

OpenFace offers several strategies to improve processing speed without compromising accuracy. The performance bottlenecks typically occur in the face detection and neural network processing stages, as shown in the following performance breakdown:

```mermaid
flowchart LR
    subgraph "OpenFace Pipeline Performance"
        A["Face Detection (dlib)"] -->|"~760ms"| B["Alignment"]
        B -->|"~10ms"| C["Neural Network"]
        C -->|"~460ms (CPU)\n~60ms (GPU)"| D["Embedding Generation"]
    end
```

*Performance measurements based on processing typical portrait images on a 3.70 GHz CPU. GPU processing significantly reduces neural network time.*

Sources: docs/faq.md

### 7.1.1 Image Preprocessing Optimization

One of the most effective ways to improve performance is to preprocess your input images before passing them to OpenFace:

1. **Resize input images** so that faces are approximately 100x100 pixels before running detection and alignment. This can dramatically reduce processing time as face detection scales with image size.

2. **Batch processing** is more efficient than processing individual images when dealing with large datasets.

Sources: docs/faq.md

### 7.1.2 dlib Optimization

Since face detection is one of the main bottlenecks, optimizing dlib can yield significant performance improvements:

```mermaid
flowchart TD
    A["dlib Optimization Options"] --> B["AVX Instructions"]
    A --> C["SSE4 Instructions"]
    A --> D["SSE2 Instructions"]
    B --> E["Fastest (requires AVX support)"]
    C --> F["Good performance on older CPUs"]
    D --> G["Baseline performance for compatibility"]
```

To compile dlib with optimized instruction sets:

1. Use the `-DUSE_AVX_INSTRUCTIONS=ON` flag when running cmake
2. If your architecture doesn't support AVX, try SSE4 or SSE2
3. This can significantly reduce face detection time

Sources: docs/faq.md

### 7.1.3 BLAS Optimization

Linear algebra operations can be optimized by using OpenBLAS instead of netlib for BLAS and LAPACK operations:

1. Ensure Torch is linked with OpenBLAS
2. This can reduce neural network forward pass time from ~460ms to ~60ms on CPU

Sources: docs/faq.md

### 7.1.4 GPU Acceleration

For neural network processing, GPU acceleration provides substantial speedup:

1. Use CUDA-enabled GPUs when available
2. Specify `cuda=True` when initializing the neural network:

```python
net = openface.TorchNeuralNet(model, imgDim, cuda=True)
```

The performance difference between CPU and GPU processing is significant for the neural network component:

| Processing Mode | Neural Network Time |
|-----------------|---------------------|
| CPU             | ~460ms              |
| GPU             | ~60ms               |

Sources: docs/faq.md, evaluation/lfw-classification.py

## 7.2 Custom Applications

OpenFace is designed as a library that can be integrated into various applications. This section covers approaches for building custom applications with OpenFace.

### 7.2.1 Core Integration Pattern

When building custom applications, the following integration pattern is recommended:

```mermaid
flowchart LR
    subgraph "Custom Application Architecture"
        A["Image Acquisition"] --> B["Face Detection\n(AlignDlib)"]
        B --> C["Face Alignment\n(AlignDlib)"]
        C --> D["Feature Extraction\n(TorchNeuralNet)"]
        D --> E["Application Logic"]
        E --> F["User Interface"]
    end
```

Sources: docs/faq.md

### 7.2.2 Creating Custom Recognition Systems

To build a custom face recognition system using OpenFace:

1. **Prepare your training data**: Collect and align face images for each person
2. **Generate embeddings**: Use `batch-represent` to create face embeddings
3. **Train a classifier**: Create a custom classifier (e.g., SVM, Random Forest)
4. **Build recognition logic**: Implement decision logic based on embedding distances or classifier predictions

The following table shows the typical components needed for different types of applications:

| Application Type | Required Components | Optional Components |
|------------------|---------------------|---------------------|
| Face Verification | AlignDlib, TorchNeuralNet | Custom threshold logic |
| Face Identification | AlignDlib, TorchNeuralNet, Classifier | Database backend |
| Face Clustering | AlignDlib, TorchNeuralNet, Clustering algorithm | Visualization tools |
| Real-time Recognition | AlignDlib, TorchNeuralNet, Classifier, Video capture | GUI frontend |

Sources: evaluation/lfw-classification.py

### 7.2.3 Handling Unknown Faces

One common requirement in real-world applications is detecting unknown faces (those not in the training set). Strategies include:

1. **Threshold-based rejection**: Set a minimum confidence threshold for classification
2. **One-class SVM**: Train a model to recognize the "known" class boundary
3. **Distance-based metrics**: Use distance from nearest neighbor in embedding space

This area is actively being developed. For the latest approaches, check issue [#144](https://github.com/cmusatyalab/openface/issues/144) in the repository.

Sources: docs/faq.md

### 7.2.4 Model Conversion for Different Platforms

For deploying to resource-constrained environments like ARM devices:

1. Use the ASCII model format for initial loading
2. Save a new binary model specific to the target architecture for faster loading

```mermaid
flowchart TD
    A["ASCII Model"] --> B["Load on Target Device"]
    B --> C["Convert to Binary Format"]
    C --> D["Save Architecture-Specific Binary"]
    D --> E["Use for Deployment"]
```

Sources: docs/faq.md

## 7.3 Extended Evaluation

OpenFace provides tools for rigorous evaluation of face recognition performance beyond basic accuracy metrics.

### 7.3.1 Comparison with Traditional Methods

The OpenFace evaluation framework allows for systematic comparison with traditional face recognition methods:

```mermaid
flowchart LR
    subgraph "Face Recognition Methods Comparison"
        A["Input Dataset"] --> B["Dataset Partitioning"]
        B --> C["Training"]
        C --> D["Evaluation"]
        
        subgraph "Methods"
            E["Eigenfaces"]
            F["Fisherfaces"]
            G["LBPH"]
            H["OpenFace (CPU/SVM)"]
            I["OpenFace (GPU/SVM)"]
        end
        
        D --> J["Accuracy Metrics"]
        D --> K["Training Time"]
        D --> L["Prediction Time"]
    end
```

OpenFace provides significantly better accuracy compared to traditional methods, especially as the number of identities increases:

| Method | 10 People | 50 People | 100 People |
|--------|-----------|-----------|------------|
| Eigenfaces | ~0.65 | ~0.45 | ~0.35 |
| Fisherfaces | ~0.70 | ~0.55 | ~0.45 |
| LBPH | ~0.70 | ~0.55 | ~0.45 |
| OpenFace | ~0.95 | ~0.90 | ~0.85 |

Sources: evaluation/lfw-classification.py

### 7.3.2 Custom Evaluation Methodologies

The `evaluation/lfw-classification.py` script demonstrates how to implement custom evaluation methodologies:

1. **Cross-validation**: Use ShuffleSplit for robust evaluation
2. **Scaling studies**: Evaluate performance as the number of identities increases
3. **Time benchmarking**: Measure training and prediction times systematically

To run a custom evaluation:

```bash
./evaluation/lfw-classification.py --lfwAligned /path/to/aligned/lfw --networkModel /path/to/model.t7 workDir
```

This produces comprehensive performance metrics and comparison visualizations.

Sources: evaluation/lfw-classification.py

### 7.3.3 Performance Visualization

OpenFace evaluation scripts generate visualizations for three key metrics:

1. **Accuracy**: How recognition accuracy scales with number of people
2. **Training time**: How training time scales with dataset size
3. **Prediction time**: How prediction time varies across methods and scales

The results are saved as PNG images in the specified working directory:

- `accuracies.png`: Classification accuracy comparison
- `trainTimes.png`: Training time comparison (logarithmic scale)
- `predictTimes.png`: Prediction time comparison (logarithmic scale)

```mermaid
flowchart TD
    A["OpenFace vs Traditional Methods"] --> B["Accuracy Analysis"]
    A --> C["Time Analysis"]
    C --> D["Training Time"]
    C --> E["Prediction Time"]
    B --> F["Shows OpenFace maintains\nhigh accuracy with\nincreasing identities"]
    D --> G["Shows OpenFace has\ncompetitive training time\ndespite complexity"]
    E --> H["Shows GPU acceleration\nprovides significant speedup"]
```

Sources: evaluation/lfw-classification.py, evaluation/classification.nn4.small2.v1/trainTimes.png, evaluation/classification.nn4.small2.v1/predictTimes.png

## 7.4 Cross-Platform Considerations

### 7.4.1 Docker Deployment Optimization

When using Docker containers, be aware of potential issues with CPU instruction compatibility:

1. **Illegal instruction errors**: Can occur when the container was built with advanced CPU flags not supported by the host
2. **Solution**: Build images from scratch rather than pulling from Docker Hub
3. **Process**:
   - Build the `opencv-dlib-torch` Dockerfile first
   - Modify the OpenFace Dockerfile to use your custom base image
   - Build the OpenFace Dockerfile

Sources: docs/faq.md

### 7.4.2 Memory Optimization

For resource-constrained environments:

1. Process smaller batches of images
2. Use smaller network models when appropriate
3. Consider model quantization techniques for deployment

Sources: docs/faq.md

## 7.5 Advanced Research Extensions

Researchers can extend OpenFace in several directions:

1. **New network architectures**: Experiment with different neural network architectures for embedding generation
2. **Domain adaptation**: Fine-tune models for specific domains (e.g., specific ethnicity groups, age ranges)
3. **Multi-modal fusion**: Combine face recognition with other biometrics
4. **Anti-spoofing**: Add liveness detection to prevent photo-based attacks

```mermaid
flowchart TD
    A["OpenFace Research Extensions"] --> B["Architectural Improvements"]
    A --> C["Domain Specialization"]
    A --> D["Security Enhancements"]
    A --> E["Multi-modal Integration"]
    
    B --> F["Custom Network Topologies"]
    B --> G["Loss Function Modifications"]
    
    C --> H["Domain Transfer Learning"]
    C --> I["Demographic-specific Models"]
    
    D --> J["Anti-spoofing Techniques"]
    D --> K["Adversarial Defense"]
    
    E --> L["Face + Voice"]
    E --> M["Face + Gait"]
```

Sources: docs/faq.md, evaluation/lfw-classification.py

By leveraging these advanced techniques, you can customize OpenFace for specific applications, optimize its performance for your hardware environment, and conduct sophisticated evaluations to ensure it meets your requirements.

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/faq.md](docs/faq.md)
- [images/performance.png](images/performance.png)

</details>



This page describes techniques and strategies for optimizing the performance of OpenFace. The focus is on reducing execution time for the face recognition pipeline, from face detection to embedding generation. For information about accuracy optimization and model training, see [Training Process](#5.2) and [Model Evaluation](#5.3).

## Performance Overview

OpenFace processes images through several sequential stages as illustrated in the Core Face Recognition Pipeline architecture diagram in the [System Architecture](#1.1) page. Each of these stages has different performance characteristics and bottlenecks.

### OpenFace Pipeline Performance Bottlenecks

```mermaid
flowchart TD
    A["Input Image"] --> B["dlib.get_frontal_face_detector()"]
    B --> C["AlignDlib.align()"]
    C --> D["TorchNeuralNet.forward()"]
    D --> E["128-d Face Embedding Vector"]
```

Sources: docs/faq.md

According to the FAQ: "More time is spent using the off-the-shelf face detector than in the deep neural network! The alignment cost is negligible." This is illustrated in the performance chart included in the FAQ.

### Execution Time Profile

The FAQ provides an example of processing time for images of John Lennon (1050×1400px) and Steve Carell (891×601px) on an 8 core 3.70 GHz CPU. The execution times can be measured using the profiling tool:

```
util/profile-pipeline.py
```

This script performs multiple runs of the pipeline and reports average execution times, helping identify which components would benefit most from optimization.

Sources: docs/faq.md

## Optimization Techniques

The following sections describe official recommendations for improving OpenFace performance.

### 1. Image Resizing for Faster Detection

```mermaid
flowchart LR
    A["Original High-Resolution Image"] --> B["cv2.resize()"]
    B --> C["dlib.get_frontal_face_detector()"]
    C --> D["AlignDlib.align()"]
```

**Recommendation**: The FAQ explicitly recommends: "Resize your images so that faces are approximately 100x100 pixels before running detection and alignment."

This optimization targets the most time-consuming part of the pipeline (face detection) and can significantly reduce processing time.

Sources: docs/faq.md

### 2. Dlib Compiler Optimization

```mermaid
flowchart TD
    A["dlib.get_frontal_face_detector()"] --> B["Compiler Flags"]
    B -- "-DUSE_AVX_INSTRUCTIONS=ON" --> C["AVX-optimized Detection"]
    B -- "Standard Compilation" --> D["Baseline Detection"]
```

According to the FAQ, dlib's performance can be significantly improved through compiler optimizations:

- Compile dlib with AVX instructions
  - Use `-DUSE_AVX_INSTRUCTIONS=ON` in the cmake command
  - If your CPU doesn't support AVX, try SSE4 or SSE2

Sources: docs/faq.md

### 3. BLAS Library Optimization for Neural Network

```mermaid
flowchart TD
    A["TorchNeuralNet.forward()"] --> B["BLAS Implementation"]
    B -- "OpenBLAS" --> C["59ms per forward pass"]
    B -- "netlib" --> D["460ms per forward pass"]
```

**Recommendation**: The FAQ states: "Make sure Torch is linking with OpenBLAS, instead of netlib for BLAS and LAPACK. From our experiments, a single neural network forward pass that executes in 460ms with netlib executes in 59ms with OpenBLAS."

This optimization can provide approximately 8x speedup for the neural network component.

Sources: docs/faq.md

## Platform-Specific Considerations

### Docker Container Optimization

When using the Docker container:

1. Pre-built Docker containers may cause "illegal instruction" errors on some CPUs due to architecture differences
2. For maximum performance, consider building the container from scratch on your target hardware:
   - Build the opencv-dlib-torch Dockerfile
   - Modify the FROM part of the OpenFace Dockerfile
   - Build the OpenFace Dockerfile

Sources: docs/faq.md

### ARM Platform Optimization

For ARM platforms, the FAQ recommends:

1. Use the ASCII model format (available from GitHub issue #42)
2. You can load the ASCII model and save a new ARM binary model for faster loading times

Sources: docs/faq.md

## Summary of Optimization Recommendations

The following table summarizes the key optimization techniques explicitly mentioned in the OpenFace documentation:

| Optimization Technique | Component | Expected Improvement | Implementation Difficulty |
|------------------------|-----------|---------------------|--------------------------|
| Resize input images to ~100x100px faces | Face Detection | Significant | Easy |
| Compile dlib with AVX/SSE instructions | Face Detection | Moderate | Medium |
| Use OpenBLAS with Torch instead of netlib | Neural Network | ~8x faster | Medium |
| Build Docker containers from scratch | System-wide | Varies | Medium |
| Use optimized model format for ARM | Model Loading | Faster loading | Medium |

Sources: docs/faq.md

---

# Page: Custom Applications

# Custom Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [batch-represent/batch_represent.py](batch-represent/batch_represent.py)
- [demos/classifier_new.py](demos/classifier_new.py)
- [demos/compare_new.py](demos/compare_new.py)
- [demos/web/create-unknown-vectors.py](demos/web/create-unknown-vectors.py)
- [util/annotate-image.py](util/annotate-image.py)

</details>



## Purpose and Scope

This document explains how to build custom applications using the OpenFace face recognition library. It covers the key building blocks, common patterns, and implementation examples to help developers create their own face recognition applications. For information about optimization of existing applications, see [Performance Optimization](#7.1).

## Core Building Blocks for Custom Applications

OpenFace provides several core components that can be used as building blocks for custom applications:

```mermaid
graph TD
    A["AlignDlib"] --> B["Face Detection & Alignment"]
    C["OpenFaceNet"] --> D["Face Representation"]
    E["Classifier/Comparator"] --> F["Recognition/Verification"]
    
    B --> D
    D --> F
    
    subgraph "Utility Components"
        G["Image Processing"]
        H["Data Management"]
        I["Batch Processing"]
    end
    
    G --> B
    H --> F
    I --> D
```

Sources: [demos/classifier_new.py:40-82](), [demos/compare_new.py:39-81](), [batch-represent/batch_represent.py:41-73]()

### Face Detection and Alignment

The first step in most face recognition applications is detecting and aligning faces in images:

```python
# Initialize the face detector and alignment tool
align = openface.AlignDlib(dlibFacePredictor)

# Detect the largest face in an image
bb = align.getLargestFaceBoundingBox(rgbImg)

# Align the face for the neural network
alignedFace = align.align(imgDim, rgbImg, bb, 
                         landmarkIndices=openface.AlignDlib.OUTER_EYES_AND_NOSE)
```

Sources: [demos/compare_new.py:50-61](), [util/annotate-image.py:43-49]()

### Face Representation

After alignment, faces are processed through the neural network to generate embeddings:

```python
# Initialize the neural network
net = openface.OpenFaceNet()
net.load_state_dict(torch.load(networkModelPath))
net.eval()

# Generate face embedding
aligned_face = (aligned_face / 255.).astype(np.float32)
aligned_face = np.expand_dims(np.transpose(aligned_face, (2, 0, 1)), axis=0)  # BCHW order
aligned_face = torch.from_numpy(aligned_face)
rep = net.forward(aligned_face)
```

Sources: [demos/compare_new.py:65-74](), [demos/classifier_new.py:88-96]()

### Classification and Comparison

Face embeddings can be used for identification (classification) or verification (comparison):

```python
# Face comparison (verification)
d = embedding1 - embedding2
distance = np.dot(d, d)  # Squared L2 distance

# Face classification (identification)
predictions = classifier.predict_proba(embedding.reshape(1, -1)).ravel()
person = labelEncoder.inverse_transform([np.argmax(predictions)])
confidence = predictions[np.argmax(predictions)]
```

Sources: [demos/compare_new.py:86-89](), [demos/classifier_new.py:189-192]()

## Common Application Patterns

### Face Comparison Application

```mermaid
flowchart TD
    A["Input Images"] --> B["Face Detection"]
    B --> C["Face Alignment"]
    C --> D["Feature Extraction"]
    D --> E["Vector Comparison"]
    E --> F["Similarity Score"]
    
    subgraph "Code Components"
        G["openface.AlignDlib"] -.-> B
        G -.-> C
        H["openface.OpenFaceNet"] -.-> D
        I["numpy.dot"] -.-> E
    end
```

The face comparison pattern is used when you need to determine if two faces belong to the same person. This is implemented in [demos/compare_new.py](), which:

1. Takes multiple images as input
2. Detects and aligns faces in each image
3. Generates embeddings for each face
4. Computes distances between embeddings
5. Reports similarity based on distance metric

Sources: [demos/compare_new.py:84-89]()

### Face Classification Application

```mermaid
flowchart TD
    A["Training Phase"] --> B["Training Images"]
    B --> C["Generate Embeddings"]
    C --> D["Train Classifier"]
    D --> E["Saved Classifier Model"]
    
    F["Inference Phase"] --> G["Input Image"]
    G --> H["Generate Embedding"]
    H --> I["Classification"]
    I --> J["Identity + Confidence"]
    
    E -.-> I
    
    subgraph "Implementation"
        K["batch_represent.py"] -.-> C
        L["classifier_new.py train"] -.-> D
        M["classifier_new.py infer"] -.-> I
    end
```

The classification pattern identifies who a person is from a set of known identities. This is implemented in [demos/classifier_new.py](), which:

1. Training phase:
   - Processes a directory of labeled face images
   - Generates embeddings for all faces
   - Trains a classifier (SVM, GMM, etc.) on these embeddings
   - Saves the trained classifier model

2. Inference phase:
   - Takes an image as input
   - Detects and aligns faces
   - Generates embeddings
   - Uses the classifier to predict identity

Sources: [demos/classifier_new.py:104-171](), [demos/classifier_new.py:174-202]()

### Batch Processing Application

For applications that need to process large numbers of images:

```mermaid
flowchart TD
    A["Input Directory"] --> B["Image Dataset"]
    B --> C["Batch Processing"]
    C --> D["Aligned Images"]
    D --> E["Generate Embeddings"]
    E --> F["Save Results"]
    
    subgraph "Components Used"
        G["openface.data.iterImgs"] -.-> B
        H["AlignDlib.align"] -.-> D
        I["OpenFaceDataset"] -.-> C
        J["OpenFaceNet.forward"] -.-> E
    end
```

This pattern is used when you need to process large datasets of images, implemented in [batch-represent/batch_represent.py]():

1. Takes a directory of images as input
2. Optionally aligns all faces
3. Creates a PyTorch Dataset and DataLoader for efficient processing
4. Generates embeddings in batches
5. Saves embeddings and labels for later use

Sources: [batch-represent/batch_represent.py:41-82](), [batch-represent/batch_represent.py:124-182]()

## Building Your Own Application

### Application Architecture

When building a custom application with OpenFace, consider this architecture:

```mermaid
graph TD
    subgraph "Core OpenFace Components"
        A["AlignDlib"] 
        B["OpenFaceNet"]
    end
    
    subgraph "Application Layer"
        C["Input Handler"]
        D["Processing Pipeline"]
        E["Output Handler"]
        F["Custom Logic"]
    end
    
    subgraph "Supporting Components"
        G["Classifiers"]
        H["Data Storage"]
        I["Visualization"]
    end
    
    C --> D
    D --> E
    F --> D
    A --> D
    B --> D
    G --> F
    D --> H
    E --> I
```

Sources: [demos/classifier_new.py:52-102](), [demos/compare_new.py:39-81]()

### Step-by-Step Implementation

#### 1. Initialize Core Components

```python
# Initialize face detection and alignment
align = openface.AlignDlib(dlibFacePredictor, dlibFaceDetector)

# Initialize face representation network
net = openface.OpenFaceNet()
net.load_state_dict(torch.load(networkModel))
net.eval()
```

Sources: [demos/classifier_new.py:262-272](), [demos/compare_new.py:113-123]()

#### 2. Implement Face Processing Pipeline

```python
def process_face(img_path):
    # Load image
    bgr_img = cv2.imread(img_path)
    rgb_img = cv2.cvtColor(bgr_img, cv2.COLOR_BGR2RGB)
    
    # Detect face
    bb = align.getLargestFaceBoundingBox(rgb_img)
    
    # Align face
    aligned_face = align.align(imgDim, rgb_img, bb)
    
    # Generate embedding
    aligned_face = preprocess_for_network(aligned_face)
    embedding = net.forward(aligned_face)
    
    return embedding
```

Sources: [demos/classifier_new.py:52-101](), [demos/compare_new.py:39-81]()

#### 3. Implement Custom Application Logic

Depending on your application needs:

- For comparison: Implement distance calculation between embeddings
- For classification: Implement classifier training and prediction
- For clustering: Implement clustering algorithms on embeddings
- For real-time processing: Implement video capture and processing

Sources: [demos/classifier_new.py:174-202](), [demos/compare_new.py:84-89]()

### Example: Creating a Face Clustering Application

Here's how to build a face clustering application:

```mermaid
flowchart TD
    A["Input Images"] --> B["Extract Faces"]
    B --> C["Generate Embeddings"]
    C --> D["Apply Clustering Algorithm"]
    D --> E["Group Similar Faces"]
    
    subgraph "Implementation"
        F["AlignDlib"] -.-> B
        G["OpenFaceNet"] -.-> C
        H["sklearn.cluster"] -.-> D
    end
```

Implementation approach:

1. Use `batch_represent.py` to generate embeddings for all images
2. Apply clustering algorithm (K-means, DBSCAN, etc.) to group similar faces
3. Visualize or save the resulting clusters

Sources: [batch-represent/batch_represent.py:41-73](), [demos/web/create-unknown-vectors.py:53-68]()

### Example: Creating an Unknown Face Detection System

```mermaid
flowchart TD
    A["Training Phase"] --> B["Generate Known Face Embeddings"]
    B --> C["Train Anomaly Detector"]
    
    D["Detection Phase"] --> E["Input Face"]
    E --> F["Generate Embedding"]
    F --> G["Calculate Distance to Known Faces"]
    G --> H["Apply Threshold"]
    H --> I["Known/Unknown Decision"]
    
    subgraph "Implementation"
        J["create-unknown-vectors.py"] -.-> B
        K["scipy.spatial.distance"] -.-> G
    end
```

Implementation approach:

1. Generate embeddings for known faces using `batch_represent.py`
2. For new faces, calculate distance to nearest known face
3. Apply a threshold to determine if the face is unknown

Sources: [demos/web/create-unknown-vectors.py:53-81]()

## Integration Considerations

### Performance Optimization

For applications that need to process large volumes of data or operate in real-time:

- Use GPU acceleration when available
- Process images in batches using PyTorch DataLoader
- Consider reducing the image resolution for initial detection
- Cache embeddings for known individuals

Sources: [batch-represent/batch_represent.py:155-170](), [demos/classifier_new.py:156-170]()

### Deployment Options

OpenFace applications can be deployed in various ways:

| Deployment Method | Advantages | Considerations |
|-------------------|------------|----------------|
| Command-line tool | Simple, scriptable | Limited user interface |
| Web service | Accessible remotely | Requires web server setup |
| Desktop application | Rich user interface | Platform-specific development |
| Mobile application | Accessibility | Requires model optimization |

Sources: [demos/classifier_new.py:205-242](), [demos/compare_new.py:92-107]()

### Input/Output Formats

Consider standardizing your application's input and output formats:

- **Inputs**: Individual images, image directories, video streams
- **Outputs**: JSON results, CSV files, visualized images, real-time UI feedback

Sources: [batch-represent/batch_represent.py:173-181](), [demos/classifier_new.py:197-202]()

## Summary

Building custom applications with OpenFace involves:

1. Using core OpenFace components for face detection, alignment, and representation
2. Implementing application-specific logic for comparison, classification, or other tasks
3. Designing appropriate input and output handling
4. Considering performance and deployment requirements

By understanding these components and patterns, you can create a wide range of face recognition applications to suit your specific needs.

---

# Page: Extended Evaluation

# Extended Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api-docs/conf.py](api-docs/conf.py)
- [evaluation/classification.nn4.small2.v1/accuracies.png](evaluation/classification.nn4.small2.v1/accuracies.png)
- [evaluation/classification.nn4.small2.v1/predictTimes.png](evaluation/classification.nn4.small2.v1/predictTimes.png)
- [evaluation/classification.nn4.small2.v1/trainTimes.png](evaluation/classification.nn4.small2.v1/trainTimes.png)
- [evaluation/lfw-classification.py](evaluation/lfw-classification.py)
- [evaluation/lfw.py](evaluation/lfw.py)

</details>



## Purpose and Scope

This document describes the extended evaluation capabilities of OpenFace, providing detailed information about the advanced evaluation techniques, metrics, and performance comparisons. While the [Model Evaluation](#5.3) page covers basic evaluation procedures, this page focuses on more advanced evaluation frameworks, methodologies, and comparison benchmarks.

The extended evaluation system in OpenFace provides tools for:
1. Comprehensive face verification evaluation on the LFW dataset
2. Comparative benchmarking against other face recognition systems
3. Performance analysis across multiple dimensions (accuracy, speed, scalability)
4. Non-standard classification experiments to assess different classification techniques

## Evaluation Framework Overview

OpenFace provides two main evaluation frameworks for advanced assessment:

```mermaid
flowchart TD
    subgraph "Extended Evaluation System"
        A["Standard LFW Verification (lfw.py)"] --> |"computes verification accuracy"| B["ROC Curves"]
        A --> |"compares with"| C["Other Systems"]
        
        D["LFW Classification (lfw-classification.py)"] --> |"compares"| E["Classification Methods"]
        D --> |"measures"| F["Performance Metrics"]
        
        B --> G["Verification Accuracy"]
        C --> G
        E --> H["Classification Accuracy"]
        F --> H
        F --> I["Training Time"]
        F --> J["Prediction Time"]
    end
```

Sources: [evaluation/lfw.py:1-313](), [evaluation/lfw-classification.py:1-426]()

### Standard LFW Verification

The standard LFW verification framework evaluates the ability of a face recognition system to determine whether two face images belong to the same person. It uses the official LFW protocol, which involves:

1. 6,000 face pairs (3,000 same person, 3,000 different people)
2. 10-fold cross-validation
3. ROC curve generation and analysis
4. Comparison with other face recognition systems

The system implements this evaluation in `lfw.py`, providing a comprehensive assessment of verification performance.

Sources: [evaluation/lfw.py:17-18](), [evaluation/lfw.py:76-88](), [evaluation/lfw.py:90-106]()

### LFW Classification

The non-standard LFW classification experiment assesses the performance of different classification techniques on facial recognition tasks. It is implemented in `lfw-classification.py` and evaluates:

1. Multiple classification methods:
   - Eigenfaces
   - Fisherfaces
   - LBPH (Local Binary Patterns Histograms)
   - OpenFace with linear SVM (CPU)
   - OpenFace with linear SVM (GPU)

2. Performance across varying numbers of people (10, 25, 50, 100)

3. Key metrics for each method:
   - Classification accuracy
   - Training time
   - Prediction time

This evaluation provides insights into the scalability and efficiency of different facial recognition approaches.

Sources: [evaluation/lfw-classification.py:17-20](), [evaluation/lfw-classification.py:53-54]()

## Evaluation Metrics and Methodology

```mermaid
flowchart TD
    subgraph "Evaluation Metrics"
        A["Face Embeddings"] -->|"L2 distance comparison"| B["Similarity Scores"]
        B -->|"threshold comparison"| C["Classification Decisions"]
        C -->|"compare with ground truth"| D["Accuracy / ROC"]
        
        E["Cross-Validation"] -->|"splits pairs"| F["Training Fold"]
        E -->|"splits pairs"| G["Testing Fold"]
        F -->|"find optimal threshold"| H["Threshold Optimization"]
        H --> I["Best Threshold"]
        G -->|"evaluate using threshold"| J["Fold Accuracy"]
        I --> J
        J -->|"average across folds"| K["Final Accuracy"]
    end
```

Sources: [evaluation/lfw.py:107-156](), [evaluation/lfw.py:169-182](), [evaluation/lfw.py:185-211]()

### Verification Metrics

The standard LFW verification evaluation uses several key metrics:

1. **Accuracy**: The percentage of correctly classified face pairs (same/different)
2. **ROC Curve**: Plots the True Positive Rate against the False Positive Rate at various threshold settings
3. **AUC (Area Under the ROC Curve)**: A single value summarizing the overall performance of the system

The evaluation process involves:

1. Computing L2 distances between face embeddings for each pair
2. Finding the optimal distance threshold on the training fold
3. Evaluating performance on the test fold using this threshold
4. Averaging results across all 10 folds

The `verifyExp` function implements this process, with ROC curves generated by `writeROC` and `plotOpenFaceROC`.

Sources: [evaluation/lfw.py:146-166](), [evaluation/lfw.py:185-211](), [evaluation/lfw.py:213-251]()

### Classification Metrics

The LFW classification evaluation uses the following metrics:

1. **Classification Accuracy**: Percentage of correctly identified individuals
2. **Training Time**: Time required to train the classifier
3. **Prediction Time**: Time required to make a classification decision

These metrics are measured for each classification method across different numbers of people to assess both accuracy and computational efficiency.

Sources: [evaluation/lfw-classification.py:178-224](), [evaluation/lfw-classification.py:227-281]()

## Benchmarking System

```mermaid
flowchart LR
    subgraph "OpenFace Pipeline"
        A["Face Alignment"] --> B["Feature Extraction"]
        B --> C["Embedding Generation"]
        C --> D["Classification/Verification"]
    end
    
    subgraph "Benchmark Systems"
        E["OpenBR v1.1.0"]
        F["DeepFace Ensemble"]
        G["Eigenfaces"]
        H["Human Performance"]
    end
    
    subgraph "Metrics Compared"
        I["Accuracy"]
        J["ROC Curves"]
        K["Speed (Training/Prediction)"]
    end
    
    D --> I
    D --> J
    D --> K
    
    E --> I
    E --> J
    F --> I
    F --> J
    G --> I
    G --> J
    G --> K
    H --> I
    H --> J
```

Sources: [evaluation/lfw.py:254-311](), [evaluation/lfw-classification.py:284-423]()

### Comparison with Other Systems

The LFW verification evaluation compares OpenFace's performance with several other face recognition systems:

1. **Human Performance**: Based on human-annotated face verification
2. **DeepFace Ensemble**: Facebook's deep learning face recognition system
3. **OpenBR v1.1.0**: Open-source biometric recognition framework
4. **Eigenfaces**: Traditional face recognition approach using principal component analysis

The comparison is visualized through ROC curves and AUC values, providing a clear assessment of where OpenFace stands relative to other systems.

Sources: [evaluation/lfw.py:257-297]()

### Performance Analysis

The LFW classification evaluation provides a comprehensive performance analysis of different face classification techniques:

1. **Accuracy Comparison**: Plots classification accuracy across different numbers of people
2. **Training Time Comparison**: Compares the time required to train different classifiers
3. **Prediction Time Comparison**: Compares the time required to make classification decisions

These comparisons help understand the trade-offs between accuracy and computational efficiency across different approaches.

Sources: [evaluation/lfw-classification.py:284-324](), [evaluation/lfw-classification.py:330-374](), [evaluation/lfw-classification.py:376-423]()

## Visualization Tools

The extended evaluation system provides several visualization tools for analyzing performance:

### ROC Curve Visualization

```mermaid
flowchart TD
    subgraph "ROC Generation Process"
        A["LFW Pair Data"] --> B["Embedding Distance Calculation"]
        B --> C["Threshold Scanning"]
        C --> D["TPR/FPR Calculation"]
        D --> E["ROC Curve Generation"]
        E --> F["AUC Calculation"]
        
        G["OpenBR Data"] --> H["Comparison ROC"]
        I["DeepFace Data"] --> H
        J["Eigenfaces Data"] --> H
        K["Human Performance Data"] --> H
        
        E --> H
        H --> L["Final ROC Comparison Plot"]
    end
```

Sources: [evaluation/lfw.py:108-144](), [evaluation/lfw.py:213-251](), [evaluation/lfw.py:254-311]()

The ROC curve visualization:
1. Plots the ROC curves for OpenFace (both average and individual folds)
2. Overlays ROC curves from other face recognition systems
3. Displays AUC values for each system
4. Provides a visual comparison of verification performance

The ROC curves are generated for each fold of the cross-validation and then averaged to produce the final curve.

### Classification Performance Visualization

The LFW classification evaluation generates three key plots:

1. **Accuracy Plot**: Compares classification accuracy across different numbers of people for each method
2. **Training Time Plot**: Compares training times (log scale) for each method
3. **Prediction Time Plot**: Compares prediction times (log scale) for each method

These plots provide a visual comparison of the performance characteristics of different face classification techniques.

Examples of these plots are included in the repository at:
- [evaluation/classification.nn4.small2.v1/trainTimes.png]()
- [evaluation/classification.nn4.small2.v1/predictTimes.png]()

Sources: [evaluation/lfw-classification.py:284-324](), [evaluation/lfw-classification.py:330-374](), [evaluation/lfw-classification.py:376-423]()

## Using the Extended Evaluation System

### Running the Standard LFW Verification

To run the standard LFW verification evaluation:

```bash
./evaluation/lfw.py <tag> <work-dir> [--lfwPairs <pairs-file>]
```

Where:
- `<tag>` is a label for the evaluation (e.g., model version)
- `<work-dir>` is the directory containing `labels.csv` and `reps.csv` files
- `<pairs-file>` (optional) is the path to the LFW pairs file (defaults to ~/openface/data/lfw/pairs.txt)

The evaluation will:
1. Compute verification accuracy across 10 folds
2. Generate ROC curves for each fold
3. Create a final ROC comparison plot

Sources: [evaluation/lfw.py:40-63](), [evaluation/lfw.py:76-88]()

### Running the LFW Classification Experiment

To run the LFW classification experiment:

```bash
./evaluation/lfw-classification.py [--lfwAligned <lfw-dir>] [--networkModel <model-path>] [--largeFont] <work-dir>
```

Where:
- `<lfw-dir>` (optional) is the directory containing aligned LFW images
- `<model-path>` (optional) is the path to the Torch network model
- `--largeFont` (optional) enables larger fonts in plots
- `<work-dir>` is the directory for storing intermediate files and results

The evaluation will:
1. Run classification experiments with Eigenfaces, Fisherfaces, LBPH, and OpenFace
2. Generate accuracy, training time, and prediction time plots

Sources: [evaluation/lfw-classification.py:61-73](), [evaluation/lfw-classification.py:85-119]()

### Interpreting Results

#### Verification Results

The standard LFW verification evaluation produces several outputs:

1. **accuracies.txt**: Contains accuracy for each fold and the average accuracy
2. **l2-roc.fold-X.csv**: ROC data for each fold
3. **roc.png**: ROC comparison plot

The key metrics to focus on are:
- Average accuracy (and standard deviation)
- AUC value for the ROC curve
- Comparison with other systems in the ROC plot

Sources: [evaluation/lfw.py:190-211](), [evaluation/lfw.py:254-311]()

#### Classification Results

The LFW classification experiment produces several outputs:

1. **accuracies.png**: Plot comparing classification accuracy
2. **trainTimes.png**: Plot comparing training times
3. **predictTimes.png**: Plot comparing prediction times
4. Cached results in pickle files for each method

When interpreting these results, consider:
- How accuracy scales with the number of people
- Trade-offs between accuracy and computational cost
- Relative performance of OpenFace compared to traditional methods

Sources: [evaluation/lfw-classification.py:284-324](), [evaluation/lfw-classification.py:330-374](), [evaluation/lfw-classification.py:376-423]()

## Extending the Evaluation System

The extended evaluation system can be customized and extended for specific needs:

1. **Adding New Comparison Systems**: Modify `plotVerifyExp` in `lfw.py` to include additional comparison systems
2. **Testing Different Classifiers**: Modify the classifier in the OpenFace evaluation in `lfw-classification.py`
3. **Evaluating on Different Datasets**: The same methodology can be applied to other face datasets

For custom evaluations, follow the structure of the existing evaluation scripts and adapt the data loading, metric calculation, and visualization components as needed.

Sources: [evaluation/lfw.py:254-311](), [evaluation/lfw-classification.py:85-119]()

## Relationship to Other Components

```mermaid
flowchart TD
    subgraph "OpenFace Pipeline"
        A["Face Detection & Alignment (AlignDlib)"] --> B["Feature Extraction (Neural Network)"]
        B --> C["Face Embedding Generation"]
    end
    
    subgraph "Extended Evaluation"
        D["Verification (lfw.py)"] 
        E["Classification (lfw-classification.py)"]
    end
    
    subgraph "Applications"
        F["Face Comparison (compare.py)"]
        G["Face Classification (classifier.py)"]
    end
    
    C --> D
    C --> E
    C --> F
    C --> G
    
    D --> H["Performance Metrics"]
    E --> H
```

Sources: [evaluation/lfw.py:1-313](), [evaluation/lfw-classification.py:1-426]()

The extended evaluation system integrates with the overall OpenFace architecture by:

1. Consuming face embeddings generated by the neural network
2. Evaluating the quality of these embeddings for verification and classification tasks
3. Providing performance metrics that guide the development and refinement of the face recognition pipeline

The evaluation results are crucial for:
- Assessing model improvements
- Comparing different neural network architectures
- Understanding the practical performance of the system in real-world scenarios

## Summary

The extended evaluation system in OpenFace provides a comprehensive framework for assessing face recognition performance. It includes:

1. Standard LFW verification evaluation for comparing with other face recognition systems
2. Non-standard LFW classification experiments for benchmarking different classification techniques
3. Detailed performance metrics including accuracy, ROC curves, and computational efficiency
4. Visualization tools for comparative analysis

These advanced evaluation capabilities are essential for understanding the strengths and limitations of the OpenFace system and guiding future improvements.