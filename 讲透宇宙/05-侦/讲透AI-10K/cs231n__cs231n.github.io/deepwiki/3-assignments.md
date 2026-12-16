<!-- source: DeepWiki mcp.deepwiki.com · repo cs231n/cs231n.github.io · page 3 Assignments · fetched 2026-11-19 -->

# Assignments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_config.yml](_config.yml)
- [assets/google-cloud-instance-gpus.png](assets/google-cloud-instance-gpus.png)
- [assignments/2017/assignment1.md](assignments/2017/assignment1.md)
- [assignments/2017/assignment2.md](assignments/2017/assignment2.md)
- [assignments/2017/assignment3.md](assignments/2017/assignment3.md)
- [assignments/2018/assignment1.md](assignments/2018/assignment1.md)
- [assignments/2018/assignment2.md](assignments/2018/assignment2.md)
- [assignments/2018/assignment3.md](assignments/2018/assignment3.md)
- [assignments/2018/spring1718_assignment3.zip](assignments/2018/spring1718_assignment3.zip)
- [assignments/2018/spring1718_assignment3_v2.zip](assignments/2018/spring1718_assignment3_v2.zip)
- [assignments/2021/assignment2.md](assignments/2021/assignment2.md)
- [assignments/2021/assignment3.md](assignments/2021/assignment3.md)
- [assignments/2021/assignment3_colab.zip](assignments/2021/assignment3_colab.zip)
- [assignments/2025/assignment1.md](assignments/2025/assignment1.md)
- [assignments/2025/assignment1_colab.zip](assignments/2025/assignment1_colab.zip)
- [index.html](index.html)

</details>



This page provides an overview of the CS231n assignment system, which constitutes the practical component of the CS231n: Deep Learning for Computer Vision course. The purpose of this document is to explain the structure, components, and relationships between the three progressive assignments that students complete during the course.

For detailed information about specific course content and lectures, see [Course Content](#2).

## Assignment Structure and Progression

CS231n comprises three assignments that build upon each other, progressively introducing more complex concepts in deep learning for computer vision:

```mermaid
graph TD
    A1["Assignment 1: Image Classification"]
    A2["Assignment 2: Neural Networks"]
    A3["Assignment 3: Advanced Techniques"]
    
    A1 --> A2
    A2 --> A3
    
    A1 --> A1_1["k-Nearest Neighbor"]
    A1 --> A1_2["Softmax Classifier"]
    A1 --> A1_3["Two-Layer Neural Network"]
    A1 --> A1_4["Image Features"]
    A1 --> A1_5["Fully Connected Networks"]
    
    A2 --> A2_1["Multi-Layer FC Networks"]
    A2 --> A2_2["Batch Normalization"]
    A2 --> A2_3["Dropout"]
    A2 --> A2_4["Convolutional Networks"]
    A2 --> A2_5["PyTorch/TensorFlow"]
    
    A3 --> A3_1["Image Captioning with RNNs"]
    A3 --> A3_2["Image Captioning with Transformers"]
    A3 --> A3_3["Network Visualization"]
    A3 --> A3_4["Generative Adversarial Networks"]
    A3 --> A3_5["Self-Supervised Learning"]
```

Sources: [index.html:15-27](), [assignments/2025/assignment1.md:12-18](), [assignments/2021/assignment2.md:12-18](), [assignments/2021/assignment3.md:12-19]()

## Assignment Codebase Organization

Each assignment follows a common directory structure with consistent file organization:

```mermaid
graph TD
    subgraph "Assignment Directory Structure"
        Root["assignment#/"] --> Notebooks["Jupyter Notebooks (.ipynb)"]
        Root --> CollectScript["collect_submission.ipynb"]
        Root --> CS231nDir["cs231n/"]
        
        CS231nDir --> Classifiers["classifiers/"]
        CS231nDir --> DataUtils["data_utils.py"]
        CS231nDir --> Layers["layers.py"]
        CS231nDir --> Optim["optim.py"]
        CS231nDir --> GradCheck["gradient_check.py"]
        CS231nDir --> Features["features.py"]
        CS231nDir --> Datasets["datasets/"]
        
        Classifiers --> KNN["k_nearest_neighbor.py"]
        Classifiers --> SoftMax["softmax.py"]
        Classifiers --> NeuralNet["neural_net.py"]
        Classifiers --> FCNet["fc_net.py"]
        
        Datasets --> GetData["get_datasets.sh"]
    end
```

Sources: [assignments/2025/assignment1_colab.zip](), [assignments/2021/assignment3_colab.zip]()

## Assignment 1: Image Classification

Assignment 1 introduces the image classification pipeline and fundamental classification algorithms.

### Components

| Component | Notebook | Purpose | Key Files |
|-----------|----------|---------|-----------|
| k-NN Classifier | knn.ipynb | Implement k-Nearest Neighbor algorithm | cs231n/classifiers/k_nearest_neighbor.py |
| Softmax Classifier | softmax.ipynb | Implement Softmax regression | cs231n/classifiers/softmax.py |
| Two-Layer Neural Network | two_layer_net.ipynb | Implement a neural network with one hidden layer | cs231n/classifiers/neural_net.py |
| Image Features | features.ipynb | Explore feature extraction methods | cs231n/features.py |
| Fully Connected Networks | FullyConnectedNets.ipynb | Implement deeper networks | cs231n/layers.py, cs231n/classifiers/fc_net.py |

Sources: [assignments/2025/assignment1.md:45-64](), [assignments/2017/assignment1.md:78-96](), [assignments/2018/assignment1.md:48-65]()

### Core Implementation Files

The core implementation for Assignment 1 revolves around these primary files:

- **data_utils.py**: Handles loading and preprocessing of the CIFAR-10 dataset
- **features.py**: Contains functions for extracting HOG and color histogram features
- **gradient_check.py**: Provides utilities for numeric gradient checking

Sources: [assignment1/cs231n/data_utils.py](), [assignment1/cs231n/features.py](), [assignment1/cs231n/gradient_check.py]()

## Assignment 2: Neural Networks and CNNs

Building on Assignment 1, this assignment focuses on deeper neural networks, regularization techniques, and convolutional networks.

### Components

| Component | Notebook | Purpose | Key Files |
|-----------|----------|---------|-----------|
| Fully Connected Networks | FullyConnectedNets.ipynb | Implement networks with arbitrary depth and optimization methods | cs231n/layers.py, cs231n/optim.py |
| Batch Normalization | BatchNormalization.ipynb | Implement batch normalization techniques | cs231n/layers.py |
| Dropout | Dropout.ipynb | Implement dropout regularization | cs231n/layers.py |
| Convolutional Networks | ConvolutionalNetworks.ipynb | Implement convolutional layers | cs231n/layers.py |
| PyTorch/TensorFlow | PyTorch.ipynb or TensorFlow.ipynb | Use deep learning frameworks | N/A |

Sources: [assignments/2021/assignment2.md:45-67](), [assignments/2017/assignment2.md:101-121](), [assignments/2018/assignment2.md:51-71]()

### Neural Network Layer Implementation

The `layers.py` file is central to Assignment 2, containing implementations of all neural network layer operations:

```mermaid
graph TD
    Layers["layers.py"] --> Affine["affine_forward/backward"]
    Layers --> ReLU["relu_forward/backward"]
    Layers --> BN["batchnorm_forward/backward"]
    Layers --> LN["layernorm_forward/backward"]
    Layers --> DO["dropout_forward/backward"]
    Layers --> Conv["conv_forward/backward"]
    Layers --> Pool["max_pool_forward/backward"]
    
    Affine --> FCNet["Fully Connected Networks"]
    ReLU --> FCNet
    BN --> BatchNorm["Batch Normalization"]
    LN --> LayerNorm["Layer Normalization"]
    DO --> Dropout["Dropout"]
    Conv --> ConvNets["Convolutional Networks"]
    Pool --> ConvNets
```

Sources: [assignment1/cs231n/layers.py]()

## Assignment 3: Advanced Techniques

The final assignment covers advanced topics in deep learning for computer vision including recurrent neural networks, network visualization, and generative models.

### Components

| Component | Notebook | Purpose | Key Files |
|-----------|----------|---------|-----------|
| Image Captioning with RNNs | RNN_Captioning.ipynb | Implement vanilla RNNs for captioning | cs231n/rnn_layers.py |
| Image Captioning with Transformers | Transformer_Captioning.ipynb | Implement Transformers for captioning | cs231n/transformer_layers.py |
| Network Visualization | Network_Visualization.ipynb | Implement saliency maps and fooling images | N/A |
| Generative Adversarial Networks | Generative_Adversarial_Networks.ipynb | Implement GANs | gan-checks.npz |
| Self-Supervised Learning | Self_Supervised_Learning.ipynb | Explore self-supervised methods | N/A |

Sources: [assignments/2021/assignment3.md:47-65](), [assignments/2017/assignment3.md:113-132](), [assignments/2018/assignment3.md:53-72]()

## Assignment Workflow

The typical workflow for completing any assignment follows this pattern:

```mermaid
graph LR
    Setup["Environment Setup"] --> Download["Download Data"]
    Download --> Implement["Implement Code"]
    Implement --> Test["Run Tests"]
    Test --> Collection["Collect Submission"]
    Collection --> Submit["Submit Assignment"]
    
    subgraph "Setup Options"
        LocalSetup["Local Development"]
        CloudSetup["Google Colab"]
    end
    
    Setup --- LocalSetup
    Setup --- CloudSetup
```

Sources: [assignments/2017/assignment1.md:20-62](), [assignments/2018/assignment2.md:22-40](), [assignments/2021/assignment3.md:22-32]()

### Environment Setup

Students can either work locally or use Google Colab:

1. **Local Setup**: 
   - Install Python 3.5+ and required dependencies
   - Set up a virtual environment
   - Download the assignment zip file

2. **Cloud Setup (Google Colab)**:
   - Use provided Colab notebooks
   - For GPU-intensive tasks (Assignment 3), GPU acceleration is recommended

Sources: [assignments/2017/assignment2.md:27-48](), [assignments/2021/assignment3.md:22-32]()

### Data Acquisition

Each assignment includes scripts to download necessary datasets:

```bash
cd cs231n/datasets
./get_datasets.sh
```

This downloads:
- **CIFAR-10**: For Assignments 1 & 2
- **MS-COCO**: For image captioning in Assignment 3
- **ImageNet validation images**: For visualization tasks in Assignment 3

Sources: [assignments/2017/assignment1.md:52-58](), [assignments/2021/assignment3.md:84-86]()

### Submission Process

The submission process is standardized across all assignments:

1. Complete all required notebook components
2. Run `collect_submission.ipynb` to:
   - Generate a zip file of your code
   - Create a PDF of all notebooks
3. Submit both files to the course submission platform (Gradescope)

Sources: [assignments/2025/assignment1.md:72-83](), [assignments/2021/assignment3.md:71-89]()

## Assignment Evolution

The assignments are frequently updated to reflect current deep learning practices. Notable evolutionary changes include:

| Year | Major Changes |
|------|--------------|
| 2017 | Three core assignments established |
| 2018 | Added TensorFlow and PyTorch options |
| 2021 | Updated with Transformers for captioning and self-supervised learning |
| 2025 | Latest version with refined notebooks and updated frameworks |

Sources: [index.html:16-41](), [assignments/2017/assignment3.md:8-19](), [assignments/2021/assignment3.md:14-46]()

## Dependencies Between Assignments

The assignments build upon each other conceptually and in terms of code reuse:

```mermaid
graph TD
    subgraph "Code Dependencies"
        DataUtils["data_utils.py"] --> KNN["k-Nearest Neighbor"]
        DataUtils --> Softmax["Softmax Classifier"]
        GradCheck["gradient_check.py"] --> NeuralNet["Neural Network"]
        
        NeuralNet --> Layers["layers.py"]
        Layers --> FCNet["Fully Connected Networks"]
        Layers --> BatchNorm["Batch Normalization"]
        Layers --> Dropout["Dropout"]
        Layers --> Conv["Convolutional Layers"]
        
        Optim["optim.py"] --> FCNet
        Optim --> Conv
        
        Conv --> RNN["RNN Layers"]
        Conv --> Transformer["Transformer Layers"]
        Conv --> NetworkVis["Network Visualization"]
        Conv --> GAN["Generative Models"]
    end
```

Sources: [assignment1/cs231n/features.py](), [assignment1/cs231n/gradient_check.py](), [assignment1/cs231n/layers.py](), [assignment1/cs231n/optim.py]()

As illustrated in the diagram, later assignments heavily depend on code components developed in earlier assignments, particularly:

- The neural network layers from Assignment 1 form the foundation for deeper networks in Assignment 2
- The convolutional networks from Assignment 2 are used as feature extractors in Assignment 3
- Optimization methods developed in Assignment 2 are applied to training more complex models in Assignment 3

---

