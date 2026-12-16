<!-- source: DeepWiki mcp.deepwiki.com · repo cs231n/cs231n.github.io · page 2 Course Content · fetched 2026-11-19 -->

# Course Content

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Gemfile](Gemfile)
- [Gemfile.lock](Gemfile.lock)
- [_config.yml](_config.yml)
- [assets/cnn/convnet.jpeg](assets/cnn/convnet.jpeg)
- [assets/cnn/maxpool.jpeg](assets/cnn/maxpool.jpeg)
- [assets/cnn/pool.jpeg](assets/cnn/pool.jpeg)
- [assets/cnn/weights.jpeg](assets/cnn/weights.jpeg)
- [assets/cnnvis/occlude.jpeg](assets/cnnvis/occlude.jpeg)
- [assets/nn3/gridsearchbad.jpeg](assets/nn3/gridsearchbad.jpeg)
- [assets/nn3/nesterov.jpeg](assets/nn3/nesterov.jpeg)
- [assets/rnn/char_level_language_model.png](assets/rnn/char_level_language_model.png)
- [assets/rnn/lstm_highway.png](assets/rnn/lstm_highway.png)
- [assets/rnn/multilayer_rnn.png](assets/rnn/multilayer_rnn.png)
- [assets/rnn/rnn_blackbox.png](assets/rnn/rnn_blackbox.png)
- [assets/rnn/types.png](assets/rnn/types.png)
- [assignments/2021/assignment2.md](assignments/2021/assignment2.md)
- [assignments/2025/assignment1.md](assignments/2025/assignment1.md)
- [assignments/2025/assignment1_colab.zip](assignments/2025/assignment1_colab.zip)
- [convnet-tips.md](convnet-tips.md)
- [convolutional-networks.md](convolutional-networks.md)
- [index.html](index.html)
- [linear-classify.md](linear-classify.md)
- [neural-networks-1.md](neural-networks-1.md)
- [neural-networks-2.md](neural-networks-2.md)
- [neural-networks-3.md](neural-networks-3.md)
- [neural-networks-case-study.md](neural-networks-case-study.md)
- [optimization-1.md](optimization-1.md)
- [optimization-2.md](optimization-2.md)
- [rnn.md](rnn.md)
- [transfer-learning.md](transfer-learning.md)
- [understanding-cnn.md](understanding-cnn.md)

</details>



This page provides a comprehensive overview of the lecture content and course materials available in CS231n: Deep Learning for Computer Vision. It serves as a roadmap to navigate through the various topics covered in the course, from foundational concepts to advanced techniques in deep learning for computer vision.

For information about specific assignments, see [Assignments](#3). For setup instructions and tutorials, see [Tutorials](#4).

## Course Structure Overview

The CS231n course is organized into distinct modules that progress from fundamental concepts to advanced techniques in deep learning for computer vision. Each module builds upon the previous one to create a comprehensive learning path.

```mermaid
flowchart TD
    subgraph "Module 0: Preparation"
        M0[Preparation] --> Setup["Software Setup"]
        M0 --> PythonTutorial["Python/NumPy Tutorial"]
    end
    
    subgraph "Module 1: Neural Networks"
        M1[Neural Networks] --> ImgClass["Image Classification"]
        M1 --> LinearClass["Linear Classification"]
        M1 --> Optimization["Optimization"]
        M1 --> Backprop["Backpropagation"]
        M1 --> NN1["NN Architecture"]
        M1 --> NN2["NN Data & Loss"]
        M1 --> NN3["NN Learning & Evaluation"]
        M1 --> NNCase["NN Case Study"]
    end
    
    subgraph "Module 2: Convolutional Neural Networks"
        M2[Convolutional NNs] --> ConvArch["CNN Architectures"]
        M2 --> ConvVis["CNN Visualization"]
        M2 --> TransferLearning["Transfer Learning"]
    end
    
    subgraph "Additional Topics"
        Extra[Additional Topics] --> RNN["Recurrent Neural Networks"]
    end
    
    M0 --> M1
    M1 --> M2
    M2 --> Extra
```

Sources: [index.html:126-259](), [_config.yml:1-25]()

## Module 0: Preparation

Before diving into the core content, the course provides essential preparatory materials to ensure students have the necessary tools and foundational knowledge.

### Software Setup

Detailed instructions for setting up the software environment required for the course assignments and exercises.

Sources: [index.html:128-132]()

### Python and NumPy Tutorial

A comprehensive tutorial covering Python programming basics and NumPy, with emphasis on their applications in machine learning and computer vision. The tutorial also includes information on using Jupyter notebooks and Google Colab.

Sources: [index.html:134-137]()

## Module 1: Neural Networks

This core module covers the fundamentals of neural networks, beginning with basic concepts and progressively building up to complete neural network implementations.

```mermaid
flowchart LR
    subgraph "Data & Problem Formulation"
        ImgClass["Image Classification"]
        LinearClass["Linear Classification"]
    end
    
    subgraph "Optimization Techniques"
        SGD["Stochastic Gradient Descent"]
        Backprop["Backpropagation"]
    end
    
    subgraph "Neural Network Components"
        NNArch["NN Architecture"]
        NNData["NN Data & Loss"]
        NNLearn["NN Learning & Evaluation"]
    end
    
    ImgClass --> LinearClass
    LinearClass --> SGD
    SGD --> Backprop
    Backprop --> NNArch
    NNArch --> NNData
    NNData --> NNLearn
    NNLearn --> NNCase["NN Case Study"]
```

Sources: [index.html:158-231]()

### Image Classification

An introduction to the image classification problem, focusing on data-driven approaches, k-Nearest Neighbor algorithm, and train/validation/test splits.

Key topics:
- L1/L2 distances
- Hyperparameter search
- Cross-validation

Sources: [index.html:160-166]()

### Linear Classification

Explores parametric approaches to image classification using Support Vector Machine and Softmax classifiers.

Key topics:
- Bias trick
- Hinge loss and cross-entropy loss
- L2 regularization

Sources: [index.html:169-176](), [linear-classify.md:1-180]()

### Optimization

Covers optimization techniques for finding the best parameters, with a focus on Stochastic Gradient Descent.

Key topics:
- Optimization landscapes
- Local search
- Learning rate
- Analytic and numerical gradients

Sources: [index.html:178-184]()

### Backpropagation

Provides intuition behind the backpropagation algorithm for computing gradients.

Key topics:
- Chain rule interpretation
- Real-valued circuits
- Patterns in gradient flow

Sources: [index.html:187-193](), [optimization-2.md:1-100]()

### Neural Networks Architecture

Introduces the architecture and components of neural networks.

Key topics:
- Biological neuron models
- Activation functions
- Neural network architecture
- Representational power

Sources: [index.html:196-202](), [neural-networks-1.md:1-120]()

### Neural Networks Data and Loss

Explores how to set up data and loss functions for neural networks.

Key topics:
- Preprocessing
- Weight initialization
- Batch normalization
- Regularization (L2/dropout)
- Loss functions

Sources: [index.html:205-211](), [neural-networks-2.md:1-140]()

### Neural Networks Learning and Evaluation

Discusses training and evaluation techniques for neural networks.

Key topics:
- Gradient checks
- Sanity checks
- Learning process monitoring
- Optimization methods (momentum, RMSprop, Adam)
- Hyperparameter optimization

Sources: [index.html:214-221](), [neural-networks-3.md:1-150]()

### Neural Networks Case Study

A practical implementation of a minimal neural network on a toy dataset, demonstrating the concepts covered in previous sections.

Sources: [index.html:224-230](), [neural-networks-case-study.md:1-80]()

## Module 2: Convolutional Neural Networks

This module builds upon the neural networks foundation to introduce convolutional neural networks (CNNs), which are specialized for processing grid-like data such as images.

```mermaid
flowchart TD
    ConvNN["Convolutional Neural Networks"]
    
    ConvNN --> ConvArch["CNN Architectures"]
    ConvNN --> ConvVis["CNN Understanding & Visualization"]
    ConvNN --> TransferLearn["Transfer Learning"]
    
    subgraph "CNN Architecture Components"
        ConvArch --> ConvLayer["Convolutional Layers"]
        ConvArch --> PoolLayer["Pooling Layers"]
        ConvArch --> ArchPatterns["Architecture Patterns"]
        ConvArch --> CaseStudies["Case Studies (AlexNet, VGG, etc.)"]
    end
    
    subgraph "Visualization Techniques"
        ConvVis --> FeatureVis["Feature Visualization"]
        ConvVis --> DeconvNets["Deconvnets"]
        ConvVis --> Embedding["t-SNE Embeddings"]
    end
    
    subgraph "Transfer Learning Approaches"
        TransferLearn --> FeatureExtractor["CNN as Feature Extractor"]
        TransferLearn --> FineTuning["Fine-tuning"]
        TransferLearn --> PretrainedModels["Pretrained Models"]
    end
```

Sources: [index.html:233-257](), [convolutional-networks.md:1-200]()

### Convolutional Neural Networks Architecture

Explores the architecture and components of convolutional neural networks.

Key topics:
- Convolutional layers
- Pooling layers
- Spatial arrangement
- Parameter sharing
- Layer patterns
- Popular architectures (AlexNet, VGGNet, etc.)

Sources: [index.html:235-243](), [convolutional-networks.md:22-182]()

### Understanding and Visualizing CNNs

Techniques for understanding and visualizing what convolutional neural networks learn.

Key topics:
- t-SNE embeddings
- Deconvnets
- Data gradients
- Fooling ConvNets
- Human comparisons

Sources: [index.html:246-251](), [understanding-cnn.md:1-25]()

### Transfer Learning

Discusses techniques for applying pre-trained CNN models to new tasks.

Key topics:
- Feature extraction
- Fine-tuning
- Domain adaptation

Sources: [index.html:254-257](), [transfer-learning.md:1-21]()

## Additional Topics

Beyond the core modules, the course covers additional topics that extend the application of deep learning for computer vision.

### Recurrent Neural Networks

An introduction to recurrent neural networks (RNNs) for processing sequential data.

Key topics:
- RNN architecture
- Character-level language models
- Multilayer RNNs
- Long Short-Term Memory (LSTM) networks

Sources: [index.html:262-268](), [rnn.md:1-323]()

## Course Progression Visualization

The following diagram illustrates how concepts in the course build upon each other, from basic machine learning principles to advanced deep learning techniques.

```mermaid
graph TD
    subgraph "Foundations"
        A["Image Classification"]
        B["Linear Classifiers"]
        C["Optimization"]
    end
    
    subgraph "Core Concepts"
        D["Backpropagation"]
        E["Neural Networks"]
        F["Training Techniques"]
    end
    
    subgraph "Advanced Topics"
        G["Convolutional Networks"]
        H["Network Visualization"]
        I["Transfer Learning"]
        J["Recurrent Networks"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    G --> I
    G --> J
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [index.html:158-268]()

## Assignments Integration

The course content is tightly integrated with three programming assignments that reinforce the theoretical concepts with practical implementation.

| Assignment | Topics | Related Course Content |
|------------|--------|------------------------|
| Assignment 1 | Image Classification, kNN, SVM, Softmax, Neural Networks | Module 1: Neural Networks |
| Assignment 2 | Fully Connected Networks, Batch Normalization, Dropout, Convolutional Networks | Module 1 & 2: Neural Networks, CNNs |
| Assignment 3 | Network Visualization, Image Captioning (RNNs & Transformers), GANs, Self-Supervised Learning | Module 2 & Additional Topics |

Sources: [index.html:17-26](), [assignments/2025/assignment1.md:1-86](), [assignments/2021/assignment2.md:1-65]()

## Course Materials Organization

The course materials are organized in a logical structure to facilitate learning and reference:

```mermaid
graph TD
    subgraph "Course Website"
        HomePage["index.html"]
        Config["_config.yml"]
    end
    
    subgraph "Course Notes"
        Module0["Preparation Module"]
        Module1["Neural Networks Module"]
        Module2["CNNs Module"]
        AddTopics["Additional Topics"]
    end
    
    subgraph "Programming Assignments"
        Assign1["Assignment 1"]
        Assign2["Assignment 2"]
        Assign3["Assignment 3"]
    end
    
    HomePage --> Module0
    HomePage --> Module1
    HomePage --> Module2
    HomePage --> AddTopics
    HomePage --> Assign1
    HomePage --> Assign2
    HomePage --> Assign3
    
    Module1 --> Assign1
    Module1 --> Assign2
    Module2 --> Assign2
    Module2 --> Assign3
    AddTopics --> Assign3
```

Sources: [index.html:1-272](), [_config.yml:1-25]()

## Summary

The CS231n course provides a comprehensive introduction to deep learning for computer vision, organized in a logical progression from fundamental concepts to advanced techniques. The course content spans from basic neural network principles to state-of-the-art convolutional and recurrent neural network architectures, with practical assignments that reinforce the theoretical concepts through implementation.

---

