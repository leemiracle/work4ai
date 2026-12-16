<!-- source: DeepWiki mcp.deepwiki.com · repo cmusatyalab/openface · page 3 Core Components · fetched 2026-11-19 -->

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

