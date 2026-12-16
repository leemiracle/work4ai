<!-- source: DeepWiki mcp.deepwiki.com · repo cs231n/cs231n.github.io · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_config.yml](_config.yml)
- [_includes/head.html](_includes/head.html)
- [_includes/header.html](_includes/header.html)
- [_layouts/default.html](_layouts/default.html)
- [_layouts/page.html](_layouts/page.html)
- [_layouts/post.html](_layouts/post.html)
- [assets/challenges.jpeg](assets/challenges.jpeg)
- [assets/classify.png](assets/classify.png)
- [assets/crossval.jpeg](assets/crossval.jpeg)
- [assets/cveg.jpeg](assets/cveg.jpeg)
- [assignments/2021/assignment2.md](assignments/2021/assignment2.md)
- [assignments/2025/assignment1.md](assignments/2025/assignment1.md)
- [assignments/2025/assignment1_colab.zip](assignments/2025/assignment1_colab.zip)
- [index.html](index.html)

</details>



CS231n is Stanford University's course on Deep Learning for Computer Vision. This repository contains the course website, assignments, tutorials, and lecture content that guide students through implementing and understanding modern computer vision algorithms using deep learning techniques.

This overview provides a high-level understanding of the CS231n repository structure, key components, and how they interrelate. For specific details about course content, refer to [Course Content](#2), assignments see [Assignments](#3), or tutorials refer to [Tutorials](#4).

Sources: [index.html:5-13](), [_config.yml:1-4]()

## Repository Structure

The CS231n repository is organized as a Jekyll-based website that hosts course materials, with assignment code and supporting modules.

**Diagram: CS231n Repository Structure**
```mermaid
graph TD
    CS231n["CS231n Repository"] --> Website["Course Website"]
    CS231n --> Assignments["Assignments"]
    CS231n --> Tutorials["Tutorials"]
    CS231n --> LectureContent["Lecture Content"]
    
    Website --> IndexHTML["index.html: Main content page"]
    Website --> Config["_config.yml: Site configuration"]
    Website --> Layouts["_layouts: Page templates"]
    
    Assignments --> Assignment1["Assignment 1: Image Classification"]
    Assignments --> Assignment2["Assignment 2: Neural Networks"]
    Assignments --> Assignment3["Assignment 3: Advanced Techniques"]
    
    Assignment1 --> KNN["knn.ipynb"]
    Assignment1 --> Softmax["softmax.ipynb"]
    Assignment1 --> TwoLayerNet["two_layer_net.ipynb"]
    Assignment1 --> Features["features.ipynb"]
    Assignment1 --> FullyConnected["FullyConnectedNets.ipynb"]
    Assignment1 --> CS231nPackage["cs231n: Utility modules"]
    
    CS231nPackage --> DataUtils["data_utils.py"]
    CS231nPackage --> Layers["layers.py"]
    CS231nPackage --> Optim["optim.py"]
    CS231nPackage --> FeaturesPy["features.py"]
    CS231nPackage --> GradientCheck["gradient_check.py"]
    
    Tutorials --> PythonNumpy["Python/NumPy Tutorial"]
    Tutorials --> SetupInstructions["Setup Instructions"]
    Tutorials --> JupyterColab["Jupyter/Colab Guidance"]
    
    LectureContent --> ImageClassification["Image Classification"]
    LectureContent --> LinearClassification["Linear Classification"]
    LectureContent --> Optimization["Optimization"]
    LectureContent --> NeuralNetworks["Neural Networks"]
    LectureContent --> ConvNets["Convolutional Networks"]
    LectureContent --> Transfer["Transfer Learning"]
```

Sources: [index.html:15-271](), [_config.yml](), [_layouts/default.html](), [_layouts/page.html](), [_layouts/post.html]()

## Course Content Organization

The course content is structured into modules that progressively build knowledge in deep learning for computer vision. Each theoretical concept is reinforced through corresponding assignment implementations.

**Diagram: Course Content to Code Mapping**
```mermaid
graph TD
    subgraph "Module 1: Neural Networks"
        ImageClass["Image Classification"] --> KNN_Concept["k-Nearest Neighbor"]
        ImageClass --> ValidationConcept["Train/Val/Test Splits"]
        LinearClass["Linear Classification"] --> SVM_Concept["Support Vector Machine"]
        LinearClass --> SoftmaxConcept["Softmax Classifier"]
        Optimization["Optimization"] --> SGD_Concept["Stochastic Gradient Descent"]
        Backprop["Backpropagation"] --> GradientConcept["Gradient Flow"]
        NeuralNets["Neural Networks"] --> FCNetConcept["Fully Connected Architecture"]
        NeuralNets --> TrainingConcept["Training Techniques"]
    end
    
    subgraph "Module 2: ConvNets"
        ConvNets["Convolutional Networks"] --> CNNArchitecture["CNN Architectures"]
        ConvNets --> Pooling["Convolution/Pooling Layers"]
        Understanding["Understanding CNNs"] --> Visualization["Network Visualization"]
        TransferLearning["Transfer Learning"] --> FineTuning["Fine-tuning Pretrained Networks"]
    end

    subgraph "Assignment Implementation"
        KNN_Concept --> KNN_Code["knn.ipynb"]
        SVM_Concept --> SVM_Code["svm.ipynb"]
        SoftmaxConcept --> Softmax_Code["softmax.ipynb"]
        FCNetConcept --> TwoLayer_Code["two_layer_net.ipynb"]
        TrainingConcept --> FullyConnected_Code["FullyConnectedNets.ipynb"]
        SGD_Concept --> Optim_Code["optim.py"]
        GradientConcept --> GradCheck_Code["gradient_check.py"]
        CNNArchitecture --> ConvNet_Code["ConvolutionalNetworks.ipynb"]
    end

    subgraph "Core Utilities"
        DataUtils_Code["data_utils.py"] --> CIFAR10["CIFAR-10 Dataset Loading"]
        Layers_Code["layers.py"] --> LayerImplementations["Neural Network Layer Implementations"]
        Features_Code["features.py"] --> FeatureExtraction["Image Feature Extraction Methods"]
    end
    
    KNN_Code --> DataUtils_Code
    Softmax_Code --> Layers_Code
    TwoLayer_Code --> Layers_Code
    FullyConnected_Code --> Layers_Code
    FullyConnected_Code --> Optim_Code
```

Sources: [index.html:157-232](), [index.html:233-258](), [assignments/2025/assignment1.md:33-44]()

## Assignment Structure

The course includes three assignments that build progressively from basic classification to advanced deep learning techniques:

### Assignment 1: Image Classification

This assignment focuses on implementing fundamental image classification algorithms:

| Notebook | Purpose | Core Implementation |
|----------|---------|---------------------|
| `knn.ipynb` | k-Nearest Neighbor classifier | Vector operations for L1/L2 distances, cross-validation |
| `softmax.ipynb` | Softmax classifier | Softmax loss and gradients |
| `two_layer_net.ipynb` | Two-layer neural network | Forward/backward passes for a simple neural network |
| `features.ipynb` | Image feature extraction | HOG features, color histograms |
| `FullyConnectedNets.ipynb` | Deep fully-connected networks | Modular layer design, backpropagation |

Key supporting modules:
- `data_utils.py`: Handles data loading and preprocessing
- `layers.py`: Contains neural network layer implementations
- `gradient_check.py`: Utilities for numerically checking gradients
- `optim.py`: Implements optimization algorithms (SGD, Adam, etc.)
- `features.py`: Contains code for feature extraction from images

Sources: [assignments/2025/assignment1.md:32-65](), [assignments/2025/assignment1_colab.zip]()

### Assignment 2: Neural Networks

The second assignment explores deeper neural network architectures and techniques:

- Multi-layer fully connected networks
- Batch normalization
- Dropout regularization
- Convolutional neural networks
- Introduction to deep learning frameworks (PyTorch/TensorFlow)

Sources: [index.html:21-23](), [assignments/2021/assignment2.md:34-43]()

### Assignment 3: Advanced Techniques

The final assignment covers cutting-edge computer vision applications:

- Image captioning with RNNs and Transformers
- Network visualization
- Style transfer
- Generative Adversarial Networks (GANs)
- Self-supervised contrastive learning

Sources: [index.html:24-26]()

## Core Implementation Modules

The `cs231n` package provides essential utilities for the assignments:

**Diagram: CS231n Module Functionality**
```mermaid
graph TD
    CS231nPackage["cs231n Package"] --> DataUtils["data_utils.py"]
    CS231nPackage --> Layers["layers.py"]
    CS231nPackage --> Optim["optim.py"]
    CS231nPackage --> GradCheck["gradient_check.py"]
    CS231nPackage --> Features["features.py"]
    
    DataUtils --> DataLoading["Dataset Loading Functions"]
    DataUtils --> DataPreprocessing["Data Preprocessing"]
    DataUtils --> DataSplitting["Train/Val/Test Splitting"]
    
    Layers --> FCLayer["Fully Connected Layer Implementation"]
    Layers --> ReLULayer["ReLU Activation"]
    Layers --> ConvLayer["Convolutional Layer"]
    Layers --> MaxPoolLayer["Max Pooling Layer"]
    Layers --> BatchNormLayer["Batch Normalization"]
    Layers --> DropoutLayer["Dropout Layer"]
    Layers --> SoftmaxLoss["Softmax Loss Function"]
    Layers --> SVMLoss["SVM Loss Function"]
    
    Optim --> SGD["Stochastic Gradient Descent"]
    Optim --> SGDMomentum["SGD with Momentum"]
    Optim --> RMSProp["RMSProp Optimizer"]
    Optim --> Adam["Adam Optimizer"]
    
    GradCheck --> NumericalGradient["Numerical Gradient Computation"]
    GradCheck --> GradientChecking["Gradient Verification Functions"]
    
    Features --> HOG["Histogram of Oriented Gradients"]
    Features --> ColorHistogram["Color Histograms"]
    Features --> FeatureStacking["Feature Stacking"]
```

Sources: [assignments/2025/assignment1_colab.zip]()

## Tutorials and Setup Resources

The repository includes several tutorials to help students get started:

1. **Software Setup Instructions**: Guides for setting up the development environment
2. **Python/NumPy Tutorial**: Introduction to Python programming and NumPy for numerical computing, with Jupyter and Colab guidance
3. **Assignment Workflow**: Instructions for working with assignment notebooks and submitting work

Sources: [index.html:126-137](), [_config.yml:21-24]()

In summary, the CS231n repository provides a comprehensive learning environment for deep learning in computer vision, with carefully structured assignments that guide students from basic classification algorithms to state-of-the-art deep learning techniques.

---

