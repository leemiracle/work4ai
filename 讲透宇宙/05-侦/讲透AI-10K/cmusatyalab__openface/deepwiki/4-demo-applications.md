<!-- source: DeepWiki mcp.deepwiki.com · repo cmusatyalab/openface · page 4 Demo Applications · fetched 2026-11-19 -->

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

