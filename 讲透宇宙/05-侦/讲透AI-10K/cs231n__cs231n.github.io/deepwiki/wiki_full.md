# Page: Overview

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

# Page: Course Content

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

# Page: Linear Classification

# Linear Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/cvplot.png](assets/cvplot.png)
- [assets/nn3/gridsearchbad.jpeg](assets/nn3/gridsearchbad.jpeg)
- [assets/nn3/nesterov.jpeg](assets/nn3/nesterov.jpeg)
- [classification.md](classification.md)
- [linear-classify.md](linear-classify.md)
- [neural-networks-1.md](neural-networks-1.md)
- [neural-networks-2.md](neural-networks-2.md)
- [neural-networks-3.md](neural-networks-3.md)
- [neural-networks-case-study.md](neural-networks-case-study.md)
- [optimization-1.md](optimization-1.md)
- [optimization-2.md](optimization-2.md)
- [python-numpy-tutorial.md](python-numpy-tutorial.md)

</details>



Linear classification is a fundamental approach to machine learning that maps input data to output class scores using linear functions. This page explores how linear classifiers work in computer vision and serves as a foundation for more complex neural network models.

## Purpose and Scope

This page explains the linear classification approach to image classification, including:
- How images are mapped to class scores using linear functions
- Interpreting what linear classifiers learn from data
- Loss functions (SVM and Softmax) that enable training
- Practical considerations for implementation

For neural network extensions of these concepts, see [Neural Networks](#2.2).

## Parameterized Mapping from Images to Label Scores

In linear classification, we define a score function that maps raw image pixels to class scores. Given a training dataset of images $x_i \in R^D$ (where each image is represented as a D-dimensional vector of pixel values), each associated with a label $y_i \in \{1...K\}$, we want to learn a mapping function that produces scores for each possible class.

### Linear Classifier Function

The score function for a linear classifier takes a simple form:

$$f(x_i, W, b) = W x_i + b$$

Where:
- $x_i$ is an image represented as a column vector (e.g., 3072×1 for a 32×32×3 CIFAR-10 image)
- $W$ is the weight matrix (e.g., 10×3072 for CIFAR-10 with 10 classes)
- $b$ is the bias vector (e.g., 10×1)

```mermaid
graph LR
    subgraph "Linear Classification Pipeline"
        X["Raw Image\nx_i [D×1]"] --> MM["Matrix\nMultiplication"]
        W["Weights\nW [K×D]"] --> MM
        MM --> ADD["Addition"]
        B["Bias\nb [K×1]"] --> ADD
        ADD --> S["Class Scores\n[K×1]"]
    end
```

Key characteristics:
- Each row of $W$ corresponds to a template for one class
- The matrix multiplication evaluates K classifiers in parallel
- The bias allows the model to account for class frequency
- After training, only $W$ and $b$ are needed for prediction

Sources: [linear-classify.md:35-50]()

## Interpreting a Linear Classifier

There are several ways to interpret what a linear classifier learns:

### Weights as Templates

Each row of the weight matrix can be visualized as a template for what the classifier is looking for in an image:

```mermaid
graph TD
    subgraph "Weight Visualization"
        W1["Class Templates"] --> T1["Ship: blue patterns (water)"]
        W1 --> T2["Car: vehicle shapes/colors"]
        W1 --> T3["Dog: dog-like features"]
    end
    
    subgraph "Classification Process"
        P1["Inner Product"] --> P2["Template Matching"]
        P2 --> P3["Highest Match = Predicted Class"]
    end
```

The weight values determine what the classifier responds to at each pixel position:
- Positive weights indicate features the classifier "likes"
- Negative weights indicate features the classifier "dislikes"
- For example, the "ship" classifier might have large positive weights for blue pixels (water)

When visualized, these weights form templates that reveal what the model looks for in each class.

Sources: [linear-classify.md:54-88]()

### Geometric Interpretation

In the high-dimensional space of images, each image is a single point, and each classifier defines a hyperplane:

```mermaid
graph TD
    subgraph "Feature Space"
        IM["Image Points"] 
        HP["Hyperplanes"]
    end
    
    subgraph "Classification"
        C1["Points Above Hyperplane: Positive Score"]
        C2["Points Below Hyperplane: Negative Score"]
        C3["Highest Score Determines Class"]
    end
    
    IM --> C1
    IM --> C2
    HP --> C1
    HP --> C2
    C1 --> C3
    C2 --> C3
```

- Each row of $W$ defines a direction in the input space
- The bias $b$ allows the hyperplane to shift from the origin
- Classification is based on which side of each hyperplane a point falls

Sources: [linear-classify.md:65-77]()

### Bias Trick

A common implementation technique is to fold the bias term into the weight matrix by adding an extra dimension to the input:

$$f(x_i, W) = W x_i$$

Where:
- $x_i$ is augmented with a constant 1: [D+1 × 1]
- $W$ includes the bias in its last column: [K × (D+1)]

This simplifies implementation by handling both weights and bias in a single matrix operation.

Sources: [linear-classify.md:90-110]()

## Loss Function

To train a linear classifier, we need a loss function that measures the quality of the current parameters. There are two main approaches:

### Multiclass Support Vector Machine Loss

The SVM loss encourages the score of the correct class to be higher than incorrect class scores by at least a margin Δ:

$$L_i = \sum_{j\neq y_i} \max(0, s_j - s_{y_i} + \Delta)$$

Where:
- $s_j$ is the score for class $j$
- $s_{y_i}$ is the score for the correct class
- $\Delta$ is the margin (typically set to 1)

This creates a "hinge loss" that only accumulates when the margin is violated.

```mermaid
graph TD
    subgraph "SVM Loss Visualization"
        S1["Correct Class Score"]
        S2["Incorrect Class Scores"]
        M["Margin (Δ)"]
        L["Loss"]
    end
    
    S2 --> C1["If (incorrect - correct + Δ) > 0"]
    C1 --"Yes"--> L1["Add to Loss"]
    C1 --"No"--> L2["No Loss"]
    
    L1 --> L
    L2 --> L
```

Example: If scores are [13, -7, 11] and class 0 is correct (with Δ=10):
- Loss for class 1: max(0, -7 - 13 + 10) = max(0, -10) = 0
- Loss for class 2: max(0, 11 - 13 + 10) = max(0, 8) = 8
- Total loss: 0 + 8 = 8

Sources: [linear-classify.md:114-143]()

### Regularization

To prevent overfitting, we add a regularization term:

$$L = \underbrace{\frac{1}{N} \sum_i L_i}_{\text{data loss}} + \underbrace{\lambda R(W)}_{\text{regularization loss}}$$

Where:
- $R(W) = \sum_k\sum_l W_{k,l}^2$ is the L2 norm squared
- $\lambda$ controls the regularization strength

L2 regularization:
- Penalizes large weights
- Encourages diffuse weight vectors (using all inputs a little rather than some inputs a lot)
- Improves generalization performance

Sources: [linear-classify.md:162-188]()

### SVM Loss Implementation

The SVM loss and its gradient can be efficiently implemented:

```python
def L_i_vectorized(x, y, W):
    scores = W.dot(x)
    margins = np.maximum(0, scores - scores[y] + 1)
    margins[y] = 0  # Don't include correct class
    loss_i = np.sum(margins)
    return loss_i
```

Sources: [linear-classify.md:191-229]()

### Softmax Classifier

The alternative to SVM is the Softmax classifier, which uses cross-entropy loss. It interprets scores as unnormalized log probabilities:

$$L_i = -\log\left(\frac{e^{f_{y_i}}}{ \sum_j e^{f_j} }\right)$$

This function:
- Converts scores to probabilities through exponentiation and normalization
- Maximizes the probability assigned to the correct class
- Is derived from cross-entropy in information theory

Sources: [linear-classify.md:264-288]()

#### Numerical Stability in Softmax

For numerical stability, it's important to shift the values before exponentiation:

```python
scores = np.array([123, 456, 789])  # Example scores
scores -= np.max(scores)  # Shift values for numerical stability
p = np.exp(scores) / np.sum(np.exp(scores))  # Safe computation
```

Sources: [linear-classify.md:290-309]()

### SVM vs. Softmax Comparison

```mermaid
graph TD
    subgraph "Comparison"
        SVM["SVM"] --> S1["Margin-based"]
        SVM --> S2["Satisfied when margins are met"]
        SVM --> S3["Local objective"]
        
        SM["Softmax"] --> SM1["Probability-based"]
        SM --> SM2["Always wants higher correct class probability"]
        SM --> SM3["Provides probability distribution"]
    end
    
    subgraph "Practical Usage"
        P["Performance"] --> P1["Usually comparable in practice"]
    end
```

Key differences:
- SVM focuses on score margins; Softmax on probability distributions
- SVM is satisfied once margins are met; Softmax always wants higher correct class probabilities
- Softmax provides interpretable probabilities (with caveats)
- In practice, performance is often comparable

Sources: [linear-classify.md:316-339]()

## Practical Considerations

### Image Data Preprocessing

Before training:
- Center the data by subtracting the mean (computed only from training data)
- Optionally scale features to a standard range
- Apply preprocessing consistently to training and test data

Sources: [linear-classify.md:111-112]()

### Implementation Tips

- Set the margin Δ=1 for SVM loss (it interacts with regularization strength)
- Use L2 regularization to prevent overfitting
- Validate hyperparameters like regularization strength
- For numerical stability in Softmax, shift values before exponentiation

## Summary

Linear classifiers provide a straightforward approach to image classification:
- They map raw pixels to class scores using $f(x) = Wx + b$
- Weights can be visualized as templates for what the model is looking for
- Training uses either SVM loss or Softmax loss with regularization
- Despite their simplicity, linear classifiers form the foundation for neural networks

The next step beyond linear classification is to introduce non-linearities and multiple layers, which leads to neural networks.

Sources: [linear-classify.md:342-345](), [neural-networks-1.md:21-28]()

---

# Page: Neural Networks

# Neural Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/nn3/gridsearchbad.jpeg](assets/nn3/gridsearchbad.jpeg)
- [assets/nn3/nesterov.jpeg](assets/nn3/nesterov.jpeg)
- [linear-classify.md](linear-classify.md)
- [neural-networks-1.md](neural-networks-1.md)
- [neural-networks-2.md](neural-networks-2.md)
- [neural-networks-3.md](neural-networks-3.md)
- [neural-networks-case-study.md](neural-networks-case-study.md)
- [optimization-1.md](optimization-1.md)
- [optimization-2.md](optimization-2.md)

</details>



This document provides a comprehensive overview of neural networks, including their architecture, training methods, and optimization techniques. Neural networks serve as the foundational architecture for understanding deep learning approaches to computer vision tasks. For convolutional neural networks specifically used in vision tasks, see [Convolutional Neural Networks](#2.3). For handling sequential data, see [Recurrent Neural Networks](#2.4).

## Basic Neural Network Concepts

Neural networks extend beyond the linear classification approaches covered in [Linear Classification](#2.1) by introducing multiple layers with non-linear transformations, allowing them to learn more complex decision boundaries.

```mermaid
graph LR
    subgraph "Model Complexity"
        LC["Linear Classifier\nf(x) = Wx + b"] --> NN["Neural Network\nf(x) = W2*σ(W1x + b1) + b2"]
    end
```

Sources: neural-networks-1.md:21-29, neural-networks-case-study.md:290-293

### From Linear Models to Neural Networks

The core innovation of neural networks is the addition of:
1. Hidden layers between input and output
2. Non-linear activation functions
3. Layer-wise organization of computation

A simple two-layer neural network computes:
```
f(x) = W2 * max(0, W1 * x + b1) + b2
```

Where `max(0, -)` is the ReLU activation function, `W1` and `W2` are weight matrices, and `b1` and `b2` are bias vectors.

## Neural Network Architecture

```mermaid
flowchart LR
    Input["Input Layer\nx"] --> |"W1, b1"| Hidden["Hidden Layer\nσ(W1x + b1)"] 
    Hidden --> |"W2, b2"| Output["Output Layer\nW2σ(W1x + b1) + b2"]
    
    subgraph "Components"
        direction TB
        Weights["Weight Matrices\nW1, W2"]
        Biases["Bias Vectors\nb1, b2"]
        Activations["Activation Functions\nσ()"]
    end
```

Sources: neural-networks-1.md:125-145, neural-networks-case-study.md:290-293

### Neurons: The Building Blocks

Each neuron performs a weighted sum of its inputs, adds a bias term, and applies an activation function:

```mermaid
graph LR
    subgraph "Neuron Structure"
        I1["Input x1"] --"w1"--> S[("Σ")]
        I2["Input x2"] --"w2"--> S
        I3["Input x3"] --"w3"--> S
        B["Bias b"] --> S
        S --> A["Activation\nFunction σ"]
        A --> O["Output"]
    end
```

Sources: neural-networks-1.md:39-47, neural-networks-1.md:61-62

### Activation Functions

Activation functions introduce non-linearity into the network, enabling it to learn complex patterns.

| Activation Function | Formula | Advantages | Disadvantages |
|---------------------|---------|------------|---------------|
| Sigmoid | σ(x) = 1/(1+e^(-x)) | Outputs between 0-1 | Saturating gradients, not zero-centered |
| Tanh | tanh(x) | Zero-centered, outputs between -1 to 1 | Still has saturation issues |
| ReLU | max(0, x) | Fast computation, no saturation for positive values | "Dying ReLU" problem |
| Leaky ReLU | max(αx, x) where α is small | Prevents dying ReLU | Additional hyperparameter α |

```mermaid
graph TD
    subgraph "Common Activation Functions"
        X["Input x"] --> S["Sigmoid"]
        X --> T["Tanh"]
        X --> R["ReLU"]
        X --> L["Leaky ReLU"]
    end
```

Sources: neural-networks-1.md:82-117

### Feed-Forward Computation

In a feed-forward neural network, the computation flows from input to output without cycles:

```python
# Forward pass for a 2-layer neural network
hidden_layer = np.maximum(0, np.dot(X, W1) + b1)  # ReLU activation
scores = np.dot(hidden_layer, W2) + b2
```

Sources: neural-networks-1.md:148-161, neural-networks-case-study.md:290-293

## Setting up the Model

### Data Preprocessing

Proper preprocessing improves convergence and model performance:

1. **Mean Subtraction**: Center data by removing the mean
   ```python
   X -= np.mean(X, axis=0)
   ```

2. **Normalization**: Scale features to have similar ranges
   ```python
   X /= np.std(X, axis=0)
   ```

**Important**: Only compute preprocessing statistics on training data, then apply the same transformations to validation/test data.

Sources: neural-networks-2.md:24-90

### Weight Initialization

Proper initialization is crucial for successful training:

| Initialization Method | Formula | Best Used For |
|-----------------------|---------|---------------|
| Small random values | W = 0.01 * np.random.randn(n_in, n_out) | Simple starting point |
| Xavier/Glorot | W = np.random.randn(n_in, n_out) / sqrt(n_in) | Sigmoid/Tanh activations |
| He initialization | W = np.random.randn(n_in, n_out) * sqrt(2/n_in) | ReLU activations |

```mermaid
flowchart TD
    I["Initialize Weights"] --> A["Choose Appropriate Scale\nBased on Layer Size"]
    A --> B["Adjust for Activation Function\n(e.g., He init for ReLU)"]
    B --> C["Initialize Biases\n(typically to zero)"]
```

**Avoid** initializing all weights to the same value (including zero), as this prevents neurons from learning different functions.

Sources: neural-networks-2.md:94-126

### Batch Normalization

Batch normalization normalizes activations within each mini-batch, helping to stabilize training:

```python
# During training (simplified)
batch_mean = np.mean(x, axis=0)
batch_var = np.var(x, axis=0)
x_norm = (x - batch_mean) / np.sqrt(batch_var + eps)
out = gamma * x_norm + beta  # gamma and beta are learnable parameters
```

This technique reduces the dependence on careful initialization and allows higher learning rates.

Sources: neural-networks-2.md:129-130

## Regularization

Regularization techniques prevent overfitting by constraining model complexity:

```mermaid
graph TD
    R["Regularization Techniques"] --> L2["L2 Regularization\nPenalty on Weight Magnitude"]
    R --> D["Dropout\nRandomly Zero Activations"]
    R --> MN["Max Norm Constraints\nCap Weight Magnitudes"]
    R --> ED["Early Stopping\nStop Before Overfitting"]
```

### L2 Regularization

Adds a penalty term to the loss function based on the squared magnitude of weights:

```
L_reg = 0.5 * λ * ∑(w²)
```

Where λ controls the regularization strength.

### Dropout

During training, randomly sets a fraction of neuron outputs to zero:

```python
# Inverted dropout (recommended implementation)
mask = (np.random.rand(*layer.shape) < keep_prob) / keep_prob
layer *= mask  # Scale retained activations by 1/keep_prob
```

Sources: neural-networks-2.md:134-225

## Loss Functions

Loss functions measure how well the network's predictions match the ground truth:

### Classification Losses

1. **Softmax Cross-Entropy Loss**:
   ```
   L = -log(e^(f_y) / ∑_j e^(f_j))
   ```
   Where `f_y` is the score for the correct class.

2. **SVM (Hinge) Loss**:
   ```
   L = ∑_j≠y max(0, f_j - f_y + 1)
   ```

### Regression Losses

1. **Mean Squared Error**:
   ```
   L = ||predictions - targets||²
   ```

2. **Mean Absolute Error**:
   ```
   L = ∑_i |predictions_i - targets_i|
   ```

Sources: neural-networks-2.md:229-280, linear-classify.md:115-138

## Training Neural Networks

### Backpropagation

Backpropagation efficiently computes gradients by applying the chain rule of calculus from the output backward through the network:

```mermaid
flowchart LR
    subgraph "Backpropagation"
        direction LR
        X["Input\nx"] --> |"Forward"| H["Hidden Layer\nActivations h"] 
        H --> |"Forward"| S["Scores\ns"] --> |"Forward"| L["Loss\nL"]
        
        L --> |"Backward\ndL/ds"| S
        S --> |"Backward\ndL/dh"| H
        H --> |"Backward\ndL/dx, dL/dW1, dL/db1"| X
    end
```

Example backpropagation implementation:

```python
# Gradient computation for softmax loss
dscores = probs.copy()
dscores[range(num_examples), y] -= 1
dscores /= num_examples

# Backpropagate through second layer
dW2 = np.dot(hidden_layer.T, dscores)
db2 = np.sum(dscores, axis=0, keepdims=True)

# Backpropagate through first layer
dhidden = np.dot(dscores, W2.T)
# Backpropagate through ReLU (gradient only flows where inputs were > 0)
dhidden[hidden_layer <= 0] = 0
dW1 = np.dot(X.T, dhidden)
db1 = np.sum(dhidden, axis=0, keepdims=True)
```

Sources: neural-networks-case-study.md:149-176, neural-networks-case-study.md:362-376, optimization-2.md:19-118

### Optimization Algorithms

Once gradients are computed, parameters are updated according to an optimization algorithm:

#### Gradient Descent Variants

1. **Vanilla Gradient Descent**:
   ```python
   W += -learning_rate * dW
   ```

2. **Gradient Descent with Momentum**:
   ```python
   v = momentum * v - learning_rate * dW
   W += v
   ```
   - Helps navigate ravines and smooth out oscillations
   - Typical momentum values: 0.9-0.99

3. **Adam (Adaptive Moment Estimation)**:
   Combines momentum and adaptive learning rates:
   ```python
   # Update biased first moment estimate
   m = beta1 * m + (1 - beta1) * dW
   # Update biased second moment estimate
   v = beta2 * v + (1 - beta2) * dW**2
   # Apply bias correction
   m_corrected = m / (1 - beta1**t)
   v_corrected = v / (1 - beta2**t)
   # Update parameters
   W += -learning_rate * m_corrected / (np.sqrt(v_corrected) + eps)
   ```
   - Typical values: β₁ = 0.9, β₂ = 0.999, ε = 1e-8

Sources: neural-networks-3.md:186-222, neural-networks-case-study.md:382-386

### Learning Rate Scheduling

Learning rate often needs adjustment during training:

1. **Step Decay**: Reduce learning rate by a factor after a set number of epochs
2. **Exponential Decay**: `lr = lr0 * e^(-kt)`
3. **1/t Decay**: `lr = lr0 / (1 + kt)`

```mermaid
graph TD
    L["Learning Rate Strategies"] --> S["Static\nFixed Value"]
    L --> D["Dynamic Scheduling"] --> SD["Step Decay"]
    D --> ED["Exponential Decay"]
    D --> TD["1/t Decay"]
    D --> CLR["Cyclic Learning Rates"]
```

Sources: neural-networks-3.md:233-242

### Monitoring Training

Key metrics to track during training:

1. **Loss**: Track both training and validation loss
2. **Accuracy**: Monitor classification accuracy on training and validation sets
3. **Weight:Update Ratio**: Should be around 1e-3
4. **Activation Distributions**: Check for saturation or "dead" neurons
5. **Weight Visualizations**: First-layer weights should show visible structure

Sources: neural-networks-3.md:98-173

## Implementation Example

Here's a complete implementation of a 2-layer neural network from the CS231n case study:

```mermaid
flowchart TD
    I["Initialize Parameters\nW1, b1, W2, b2"] --> F["Forward Pass\n1. Compute hidden layer (ReLU)\n2. Compute scores"]
    F --> L["Compute Loss\n1. Softmax probabilities\n2. Cross-entropy loss\n3. Regularization loss"]
    L --> B["Backward Pass\n1. Gradient on scores\n2. Backprop to W2, b2\n3. Backprop through ReLU\n4. Backprop to W1, b1"]
    B --> U["Update Parameters\nW -= learning_rate * dW"]
    U --> F
```

The full training loop from [neural-networks-case-study.md:330-386]() includes:

1. Parameter initialization with small random values
2. Forward pass with ReLU activation
3. Softmax cross-entropy loss computation
4. Gradient calculation via backpropagation
5. Parameter updates using gradient descent

This template can be extended to deeper networks by adding more layers and corresponding parameters.

## Practical Considerations

### Hyperparameter Selection

Important hyperparameters to tune:

| Hyperparameter | Typical Values | Notes |
|----------------|----------------|-------|
| Learning rate | 1e-4 to 1e-1 | Most important; often use log scale search |
| Weight decay (λ) | 1e-4 to 1e-2 | Controls L2 regularization strength |
| Network architecture | [input_size, 50-1000, output_size] | Depends on problem complexity |
| Batch size | 32, 64, 128, 256 | Limited by GPU memory |
| Dropout rate | 0.5 for hidden, 0.2 for input | Higher values = stronger regularization |

### Gradient Checking

To verify correct gradient implementation:
1. Compute analytic gradients via backpropagation
2. Compute numerical gradients via finite differences
3. Compare using relative error: `|analytic - numerical| / (|analytic| + |numerical|)`

For a correctly implemented backpropagation, relative error should be less than 1e-7.

Sources: neural-networks-3.md:34-84

## Summary

Neural networks enable learning complex non-linear functions through:
- Multiple layers of processing
- Non-linear activation functions
- Efficient gradient computation via backpropagation
- Advanced optimization algorithms

These fundamentals form the base for more specialized architectures like [Convolutional Neural Networks](#2.3) (CNNs) and [Recurrent Neural Networks](#2.4) (RNNs). While this document covers the general principles, those specialized architectures introduce additional techniques that make them particularly well-suited for their respective domains.

Sources: neural-networks-1.md, neural-networks-2.md, neural-networks-3.md, neural-networks-case-study.md:423-426

---

# Page: Convolutional Neural Networks

# Convolutional Neural Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/cnn/convnet.jpeg](assets/cnn/convnet.jpeg)
- [assets/cnn/maxpool.jpeg](assets/cnn/maxpool.jpeg)
- [assets/cnn/pool.jpeg](assets/cnn/pool.jpeg)
- [assets/cnn/weights.jpeg](assets/cnn/weights.jpeg)
- [assets/cnnvis/occlude.jpeg](assets/cnnvis/occlude.jpeg)
- [convnet-tips.md](convnet-tips.md)
- [convolutional-networks.md](convolutional-networks.md)
- [transfer-learning.md](transfer-learning.md)
- [understanding-cnn.md](understanding-cnn.md)

</details>



This document provides a technical overview of Convolutional Neural Networks (CNNs) as implemented in the CS231n course materials. CNNs are a specialized type of neural network designed primarily for processing grid-like data such as images. For information about Recurrent Neural Networks, see [Recurrent Neural Networks](#2.4), and for General Neural Networks fundamentals, see [Neural Networks](#2.2).

## 1. Architecture Overview

Convolutional Neural Networks make the explicit assumption that inputs are images, allowing them to encode certain properties into the architecture that make the forward function more efficient and vastly reduce the number of parameters compared to standard neural networks.

```mermaid
graph LR
    Input["Input Volume\n(width x height x depth)"] --> CONV["Convolutional Layers"]
    CONV --> RELU["Activation Function\n(ReLU)"]
    RELU --> POOL["Pooling Layers"]
    POOL --> FC["Fully Connected Layers"]
    FC --> Output["Output\n(Class Scores)"]
    
    style Input fill:white,stroke:black
    style CONV fill:white,stroke:black
    style RELU fill:white,stroke:black
    style POOL fill:white,stroke:black
    style FC fill:white,stroke:black
    style Output fill:white,stroke:black
```

Unlike regular Neural Networks that arrange neurons in a single dimension, CNNs arrange neurons in three dimensions:
- **Width** (spatial dimension)
- **Height** (spatial dimension)
- **Depth** (channel dimension)

For example, CIFAR-10 input images would have a volume of 32x32x3, and throughout the network, the width and height dimensions typically shrink while the depth dimension increases.

Each layer in a CNN transforms an input 3D volume to an output 3D volume through a differentiable function that may or may not have parameters.

Sources: [convolutional-networks.md:22-46](/)

## 2. CNN Layers

### 2.1 Convolutional Layer

The Convolutional Layer is the core building block of CNNs that performs most of the computational heavy lifting.

#### Local Connectivity

Unlike fully-connected networks, each neuron in a convolutional layer connects only to a local region of the input volume spatially, but to the full depth. This local region is called the **receptive field**.

#### Parameter Sharing

To control the number of parameters, CNNs use a parameter sharing scheme where all neurons in a given depth slice use the same weights and bias.

```mermaid
graph LR
    subgraph "Convolutional Layer Operation"
        Input["Input Volume"] --> Filter["Filters/Kernels"]
        Filter --> Convolution["Convolution Operation"]
        Convolution --> FeatureMaps["Feature Maps\n(Output Volume)"]
    end
    
    style Input fill:white,stroke:black
    style Filter fill:white,stroke:black
    style Convolution fill:white,stroke:black
    style FeatureMaps fill:white,stroke:black
```

#### Hyperparameters

The convolutional layer has four main hyperparameters:

| Hyperparameter | Description |
|----------------|-------------|
| Number of filters (K) | Determines the depth of the output volume |
| Filter size (F) | The spatial extent of filters (e.g., 3x3, 5x5) |
| Stride (S) | Step size when sliding the filter |
| Zero-padding (P) | Number of zeros padded around the border |

The spatial dimensions of the output volume are calculated as:
- Width: (W₁ - F + 2P)/S + 1
- Height: (H₁ - F + 2P)/S + 1
- Depth: K

Common settings include F=3, S=1, P=1, which preserves the spatial dimensions of the input.

Sources: [convolutional-networks.md:81-180](/)

### 2.2 Pooling Layer

The Pooling Layer is placed between successive convolutional layers to reduce the spatial size of the representation, reducing parameters and computation while controlling overfitting.

```mermaid
graph TD
    subgraph "Max Pooling Example (2x2, stride 2)"
        Input["Input\n[4x4]"] --> Pool["Pooling Operation"]
        Pool --> Output["Output\n[2x2]"]
        
        subgraph "Detail"
            d1["9 4\n5 2"] --> max1["Max=9"]
            d2["3 6\n1 8"] --> max2["Max=8"]
            d3["2 3\n7 1"] --> max3["Max=7"]
            d4["5 8\n9 4"] --> max4["Max=9"]
        end
    end
    
    style Input fill:white,stroke:black
    style Pool fill:white,stroke:black
    style Output fill:white,stroke:black
    style d1 fill:white,stroke:black
    style d2 fill:white,stroke:black
    style d3 fill:white,stroke:black
    style d4 fill:white,stroke:black
    style max1 fill:white,stroke:black
    style max2 fill:white,stroke:black
    style max3 fill:white,stroke:black
    style max4 fill:white,stroke:black
```

The pooling operation:
- Operates independently on each depth slice
- Resizes spatially using operations like MAX, AVG, or L2-norm
- Typically uses F=2, S=2 (discarding 75% of activations)
- Usually does not use padding

Max pooling has become more popular than average pooling, as it tends to work better in practice.

Sources: [convolutional-networks.md:204-235](/)

### 2.3 Normalization Layer

Many types of normalization layers have been proposed for use in CNNs, sometimes with the intention of implementing inhibition schemes observed in the biological brain. However, these layers have fallen out of favor as their contribution has been shown to be minimal.

Sources: [convolutional-networks.md:237-242](/)

### 2.4 Fully-Connected Layer

Neurons in a fully-connected layer have connections to all activations in the previous layer, just as in regular neural networks. Their activations are computed with a matrix multiplication followed by a bias offset.

Sources: [convolutional-networks.md:244-247](/)

## 3. Converting FC Layers to CONV Layers

An interesting property of CNNs is that fully-connected layers can be converted to convolutional layers and vice versa:

```mermaid
flowchart LR
    subgraph "FC to CONV Conversion"
        FC["Fully Connected\nLayer"] -->|"Convert"| CONV["Convolutional Layer\nwith Filter Size = Input Size"]
    end
    
    subgraph "Application"
        Original["224x224 Input\n↓\n7x7x512 Feature Volume\n↓\nFC layers"] -->|"Convert FC to CONV"| Converted["384x384 Input\n↓\n12x12x512 Feature Volume\n↓\n6x6x1000 Output"]
    end
    
    style FC fill:white,stroke:black
    style CONV fill:white,stroke:black
    style Original fill:white,stroke:black
    style Converted fill:white,stroke:black
```

This conversion allows for:
- Efficient sliding of the original CNN across larger images
- Processing images of different sizes
- Getting spatial outputs rather than a single vector of class scores

Conversion examples:
- An FC layer looking at a 7x7x512 volume can be expressed as a CONV layer with F=7, P=0, S=1
- The resulting output would be 1x1x4096 (assuming 4096 neurons in the FC layer)

This technique is often used to get better performance by:
1. Resizing an image to make it bigger
2. Using a converted ConvNet to evaluate class scores at many spatial positions
3. Averaging the class scores

Sources: [convolutional-networks.md:249-272](/)

## 4. CNN Architectures

CNNs are typically built by stacking convolutional, ReLU, pooling, and fully-connected layers in a specific pattern.

### 4.1 Example Architecture

A simple CNN for CIFAR-10 classification might have the architecture [INPUT - CONV - RELU - POOL - FC]:

| Layer | Details | Output Size |
|-------|---------|-------------|
| INPUT | Raw pixel values | 32x32x3 |
| CONV | Apply filters | 32x32x12 (with 12 filters) |
| RELU | Apply ReLU activation | 32x32x12 |
| POOL | Downsample spatially | 16x16x12 |
| FC | Compute class scores | 1x1x10 |

Sources: [convolutional-networks.md:47-69](/)

### 4.2 Deeper Architectures

Modern CNN architectures can be much deeper, with popular models including:

```mermaid
graph TD
    subgraph "Common CNN Architectures"
        LeNet["LeNet\n(1998)\n5 layers"] --> AlexNet["AlexNet\n(2012)\n8 layers"]
        AlexNet --> ZFNet["ZFNet\n(2013)\nRefined AlexNet"]
        ZFNet --> VGGNet["VGGNet\n(2014)\n16-19 layers"]
        ZFNet --> GoogLeNet["GoogLeNet\n(2014)\n22 layers\nInception modules"]
    end
    
    style LeNet fill:white,stroke:black
    style AlexNet fill:white,stroke:black
    style ZFNet fill:white,stroke:black
    style VGGNet fill:white,stroke:black
    style GoogLeNet fill:white,stroke:black
```

Each architecture has its own characteristics:
- **LeNet**: Early CNN for digit recognition
- **AlexNet**: First large-scale CNN on ImageNet, used ReLU activations
- **ZFNet**: Refined AlexNet with better hyperparameters
- **VGGNet**: Used very small 3x3 filters consistently throughout
- **GoogLeNet**: Introduced inception modules to reduce parameters

Sources: [convolutional-networks.md:15-19](/)

## 5. Transfer Learning with CNNs

Due to the large computational cost of training CNNs from scratch, it's common to use pre-trained models for new tasks. There are three main transfer learning approaches:

1. **CNN as a fixed feature extractor**: Remove the last fully-connected layer of a pre-trained CNN and use the rest as a feature extractor for a new dataset.

2. **Fine-tuning the CNN**: Not only replace the classifier but also fine-tune the weights of the pre-trained network by continuing backpropagation.

3. **Using pre-trained models**: Leverage publicly available model checkpoints for fine-tuning.

The choice of approach depends on the size of the new dataset and its similarity to the original dataset:

| Dataset Size | Similar to Original | Different from Original |
|-------------|---------------------|-------------------------|
| Small | Linear classifier on CNN codes | Linear classifier from earlier features |
| Large | Fine-tune through network | Pre-trained initialization + fine-tuning |

Sources: [transfer-learning.md:16-29](/)

## 6. Visualizing and Understanding CNNs

Several approaches have been developed to understand and visualize CNNs:

1. **Visualizing activations**: Showing the activations during the forward pass
2. **Visualizing filters**: Displaying the learned weights, especially in the first layer
3. **Maximally activating images**: Finding and visualizing images that maximally activate a neuron
4. **Embedding with t-SNE**: Visualizing the topology of the representation space
5. **Occlusion studies**: Plotting class probability as a function of occluder position

```mermaid
graph TD
    subgraph "CNN Visualization Techniques"
        CNN["Convolutional\nNeural Network"] --> Activations["Layer Activations\nVisualization"]
        CNN --> Filters["Filter Weights\nVisualization"]
        CNN --> MaxImages["Maximally Activating\nImages"]
        CNN --> tSNE["t-SNE Embedding\nof CNN Codes"]
        CNN --> Occlusion["Occlusion\nStudies"]
        CNN --> Gradients["Gradient-based\nVisualizations"]
    end
    
    style CNN fill:white,stroke:black
    style Activations fill:white,stroke:black
    style Filters fill:white,stroke:black
    style MaxImages fill:white,stroke:black
    style tSNE fill:white,stroke:black
    style Occlusion fill:white,stroke:black
    style Gradients fill:white,stroke:black
```

These visualization techniques help researchers understand what features the CNN is learning and how it makes decisions.

Sources: [understanding-cnn.md:10-70](/)

## 7. Practical Tips for Training CNNs

### 7.1 Addressing Overfitting

CNNs with many parameters can easily overfit training data. Common methods to combat this include:

**Data Augmentation**:
- Flipping training images over x-axis
- Sampling random crops/scales from the original image
- Jittering the colors

**Dropout**:
- Apply dropout to fully connected layers
- Can also be applied to convolutional layers, but usually with a lower dropout rate since early conv layers have fewer parameters

Sources: [convnet-tips.md:7-17](/)

## 8. Implementation Considerations

### 8.1 Matrix Multiplication Implementation

The convolution operation can be implemented efficiently as a large matrix multiplication:

1. Use **im2col** to convert local image regions to columns in a matrix
2. Reshape filter weights into rows
3. Perform one large matrix multiplication
4. Reshape the result back to the proper output dimensions

This approach leverages optimized BLAS libraries for matrix multiplication but may use more memory due to the duplication of elements.

### 8.2 Dilated Convolutions

A recent development is the introduction of dilated convolutions, which have spaces between each cell in the filter. This allows for:
- Merging spatial information more aggressively with fewer layers
- Rapidly growing the effective receptive field of neurons

Sources: [convolutional-networks.md:189-202](/)

## Summary

Convolutional Neural Networks are powerful models specifically designed for processing grid-like data such as images. Their specialized architecture leverages spatial properties of the data through local connectivity and parameter sharing, making them more efficient than fully-connected networks for image tasks. By stacking convolutional, pooling, and fully-connected layers, CNNs can learn hierarchical representations of visual data, from simple edges and textures to complex objects and scenes.

---

# Page: Recurrent Neural Networks

# Recurrent Neural Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Gemfile](Gemfile)
- [Gemfile.lock](Gemfile.lock)
- [assets/rnn/char_level_language_model.png](assets/rnn/char_level_language_model.png)
- [assets/rnn/lstm_highway.png](assets/rnn/lstm_highway.png)
- [assets/rnn/multilayer_rnn.png](assets/rnn/multilayer_rnn.png)
- [assets/rnn/rnn_blackbox.png](assets/rnn/rnn_blackbox.png)
- [assets/rnn/types.png](assets/rnn/types.png)
- [rnn.md](rnn.md)

</details>



This page documents Recurrent Neural Networks (RNNs) as covered in the CS231n course materials. RNNs are essential for processing sequential data where order matters, enabling models to handle variable-length inputs and outputs. This page covers basic RNN principles, architecture variations, implementation considerations, and advances like LSTM networks that address the vanishing gradient problem.

For information about implementation in assignments, see [Assignment 3: Advanced Techniques](#3.3).

## Introduction to RNN

Traditional neural networks accept fixed-size inputs and produce fixed-size outputs. RNNs extend this capability by operating over sequences, allowing more flexible architectures. The key innovation is that RNNs maintain an internal state that gets updated as they process a sequence, enabling them to "remember" information from previous steps.

### RNN Architecture Types

```mermaid
graph LR
    subgraph "One-to-One (Vanilla NN)"
        A1["Input"] --> B1["Hidden Layer"] --> C1["Output"]
    end
    
    subgraph "One-to-Many (e.g., Image Captioning)"
        A2["Image"] --> B2["RNN"] --> C2_1["Word 1"]
        B2 --> C2_2["Word 2"]
        B2 --> C2_3["Word 3"]
    end
    
    subgraph "Many-to-One (e.g., Sentiment Analysis)"
        A3_1["Word 1"] --> B3["RNN"]
        A3_2["Word 2"] --> B3
        A3_3["Word 3"] --> B3
        B3 --> C3["Sentiment"]
    end
    
    subgraph "Many-to-Many (e.g., Translation)"
        A4_1["Word 1"] --> B4["Encoder RNN"]
        A4_2["Word 2"] --> B4
        B4 --> D4["Decoder RNN"] --> C4_1["Output 1"]
        D4 --> C4_2["Output 2"]
    end
    
    subgraph "Many-to-Many (Synchronized)"
        A5_1["Frame 1"] --> B5_1["RNN"] --> C5_1["Label 1"]
        A5_2["Frame 2"] --> B5_2["RNN"] --> C5_2["Label 2"]
        A5_3["Frame 3"] --> B5_3["RNN"] --> C5_3["Label 3"]
        B5_1 --> B5_2
        B5_2 --> B5_3
    end
```

RNNs support various configurations:

- **One-to-One**: Standard neural network, single input to single output
- **One-to-Many**: Single input produces a sequence (e.g., image captioning)
- **Many-to-One**: Sequence input produces single output (e.g., sentiment analysis)
- **Many-to-Many**: Sequence input to sequence output (e.g., machine translation)
- **Many-to-Many (synchronized)**: Each input in sequence produces corresponding output (e.g., video frame classification)

Sources: [rnn.md:25-40](rnn.md:25-40)

### Why CNNs Are Insufficient for Sequential Data

Convolutional networks cannot effectively handle variable-length inputs and outputs because:
- They require fixed input dimensions
- They lack the ability to maintain state across sequence elements
- They cannot naturally model temporal dependencies

For tasks like video captioning, where inputs have variable frame counts and outputs are variable-length captions, RNNs provide a more suitable architecture.

Sources: [rnn.md:50-54](rnn.md:50-54)

## RNN Mathematical Formulation

### Recurrence Relation

```mermaid
graph LR
    X["x_t (input)"] --> RNN["RNN"]
    H_prev["h_{t-1} (previous state)"] --> RNN
    RNN --> Y["y_t (output)"]
    RNN --> H_next["h_t (new state)"]
```

The core of an RNN is a recurrence formula with parameters W:

```
h_t = f_W(h_{t-1}, x_t)
```

For a vanilla RNN, this typically takes the form:

```
h_t = tanh(W_{hh}h_{t-1} + W_{xh}x_t)
```

And the output at each timestep:

```
y_t = W_{hy}h_t
```

Where:
- h_t is the hidden state at time t
- x_t is the input at time t
- W_hh, W_xh, W_hy are weight matrices
- tanh is the hyperbolic tangent activation function

Sources: [rnn.md:70-110](rnn.md:70-110)

## Character-level Language Model Example

A practical example of an RNN is a character-level language model that predicts the next character in a sequence based on previous characters.

```mermaid
graph LR
    subgraph "Training on 'hello'"
        H["h (one-hot)"] --> RNN1["RNN"]
        RNN1 --> P1["Predict next: e"]
        RNN1 --> State1["h_1"]
        
        E["e (one-hot)"] --> RNN2["RNN"]
        State1 --> RNN2
        RNN2 --> P2["Predict next: l"]
        RNN2 --> State2["h_2"]
        
        L1["l (one-hot)"] --> RNN3["RNN"]
        State2 --> RNN3
        RNN3 --> P3["Predict next: l"]
        RNN3 --> State3["h_3"]
        
        L2["l (one-hot)"] --> RNN4["RNN"]
        State3 --> RNN4
        RNN4 --> P4["Predict next: o"]
    end
```

Process:
1. Each character is encoded as a one-hot vector
2. At each step, the RNN predicts a probability distribution over the next character
3. During training, the actual next character in the sequence is the target
4. The network learns to predict characters based on context

Sources: [rnn.md:118-186](rnn.md:118-186)

## Multilayer RNNs

For more complex tasks, RNNs can be stacked to create deeper networks:

```mermaid
graph TD
    X["Input x_t"] --> RNN1["RNN Layer 1"]
    RNN1 --> H1["Hidden state h_1"]
    H1 --> RNN2["RNN Layer 2"]
    RNN2 --> H2["Hidden state h_2"]
    H2 --> RNN3["RNN Layer 3"]
    RNN3 --> Y["Output y_t"]
```

Each RNN layer has its own set of weights and passes its hidden state to the next layer. This increased depth allows the network to learn more complex patterns and relationships in the data.

Sources: [rnn.md:190-206](rnn.md:190-206)

## The Vanishing Gradient Problem

When training RNNs with backpropagation through time, gradients must flow backward through many time steps. In vanilla RNNs, this leads to problems:

### Gradient Flow in Vanilla RNNs

The gradient of the loss L_t with respect to weights W_hh:

```
∂L_t/∂W_hh = (∂L_t/∂h_t)(∏_{i=2}^T ∂h_i/∂h_{i-1})(∂h_1/∂W_hh)
```

For vanilla RNNs:

```
∂h_t/∂h_{t-1} = tanh'(W_hh·h_{t-1} + W_xh·x_t)·W_hh
```

This creates two problems:
1. **Vanishing gradients**: When the largest singular value of W_hh is less than 1, gradients become extremely small for long sequences, preventing the network from learning long-term dependencies
2. **Exploding gradients**: When the largest singular value of W_hh is greater than 1, gradients can become extremely large, causing numerical instability

Sources: [rnn.md:218-246](rnn.md:218-246)

## Long Short-Term Memory (LSTM)

LSTMs address the vanishing gradient problem through a more sophisticated cell architecture.

### LSTM Architecture

```mermaid
graph TD
    X["Input x_t"] --> Concat["Concatenate"]
    H_prev["Previous h_{t-1}"] --> Concat
    
    Concat --> FG["Forget Gate (f_t)"]
    Concat --> IG["Input Gate (i_t)"]
    Concat --> OG["Output Gate (o_t)"]
    Concat --> G["Candidate Values (g_t)"]
    
    FG -->|"f_t"| Mult1["Multiply"]
    C_prev["Previous c_{t-1}"] --> Mult1
    
    IG -->|"i_t"| Mult2["Multiply"]
    G -->|"g_t"| Mult2
    
    Mult1 --> Add["Add"]
    Mult2 --> Add
    
    Add --> C_new["New c_t"]
    C_new --> Tanh["tanh"]
    
    Tanh --> Mult3["Multiply"]
    OG -->|"o_t"| Mult3
    
    Mult3 --> H_new["New h_t"]
```

LSTM introduces:
- A **cell state** (c_t) that acts as a memory highway across time steps
- Three **gates** that control information flow:
  - **Forget gate** (f_t): Controls what to remove from the cell state
  - **Input gate** (i_t): Controls what new information to add
  - **Output gate** (o_t): Controls what to output from the cell state

### LSTM Formulation

```
f_t = σ(W_{hf}h_{t-1} + W_{xf}x_t)
i_t = σ(W_{hi}h_{t-1} + W_{xi}x_t)
o_t = σ(W_{ho}h_{t-1} + W_{xo}x_t)
g_t = tanh(W_{hg}h_{t-1} + W_{xg}x_t)
c_t = f_t ⊙ c_{t-1} + i_t ⊙ g_t
h_t = o_t ⊙ tanh(c_t)
```

Where ⊙ represents element-wise multiplication.

### LSTM Gradient Highway

```mermaid
graph LR
    subgraph "Gradient Flow Comparison"
        subgraph "Vanilla RNN"
            h0["h_0"] --> h1["h_1"] --> h2["h_2"] --> h3["h_3"]
            G3["∂L/∂h_3"] -->|"Diminishing gradient"| G0["∂L/∂h_0"]
        end
        
        subgraph "LSTM"
            c0["c_0"] --> c1["c_1"] --> c2["c_2"] --> c3["c_3"]
            GC3["∂L/∂c_3"] -->|"Gradient highway"| GC0["∂L/∂c_0"]
        end
    end
```

The LSTM's cell state provides a direct path for gradients to flow backward through time steps. When the forget gate is set to 1, information in the cell state is preserved unchanged, allowing gradients to flow back without significant attenuation.

Sources: [rnn.md:252-323](rnn.md:252-323)

## Applications of RNNs in Computer Vision

In the context of CS231n (Computer Vision), RNNs are used for:

1. **Image Captioning**: Converting images to text descriptions
2. **Video Classification**: Analyzing sequences of video frames
3. **Action Recognition**: Identifying activities in video sequences
4. **Visual Question Answering**: Generating text answers about image content

The CS231n course includes programming assignments on image captioning with RNNs in [Assignment 3](#3.3).

## Conclusion

RNNs provide a powerful framework for processing sequential data by maintaining state across time steps. While vanilla RNNs suffer from gradient flow issues with long sequences, architectures like LSTM effectively address these limitations, enabling the learning of long-range dependencies. Their ability to handle variable-length sequences makes them essential for many applications in computer vision, natural language processing, and other fields involving sequential data.

Sources: [rnn.md](rnn.md)

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CS_231n__NeRF_write_up.pdf](CS_231n__NeRF_write_up.pdf)
- [adversary-attacks.md](adversary-attacks.md)
- [assets/adversary-1.png](assets/adversary-1.png)
- [assets/adversary-2.png](assets/adversary-2.png)
- [assets/defensive-distillation.png](assets/defensive-distillation.png)
- [assets/denoising-block.png](assets/denoising-block.png)

</details>



This page covers specialized topics in deep learning for computer vision that extend beyond the core course material. Advanced topics covered in CS231n include adversarial attacks, neural radiance fields (NeRF), and other cutting-edge techniques. These topics represent active areas of research in computer vision and demonstrate how deep learning models can be challenged, improved, or applied to complex tasks.

## Adversarial Attacks and Defenses

Adversarial attacks are techniques that can cause deep learning models to make incorrect predictions by adding carefully crafted perturbations to input data. Despite being imperceptible to humans, these perturbations can completely fool state-of-the-art vision models.

### Types of Adversarial Attacks

Adversarial attacks can be categorized in several ways:

| Attack Type | Description |
|-------------|-------------|
| **Poisoning Attack** | Occurs during model training by injecting corrupted data into the training set |
| **Evasion Attack** | Occurs during inference by modifying test examples to cause misclassification |
| **White-box Attack** | Attacker has complete knowledge of model architecture and parameters |
| **Black-box Attack** | Attacker has limited or no knowledge of the model's internals |

Adversarial goals can range from simply reducing a model's confidence in its predictions to forcing specific misclassifications:

1. **Confidence Reduction**: Decreasing the model's confidence without changing the prediction class
2. **Untargeted Misclassification**: Causing the model to predict any incorrect class
3. **Targeted Misclassification**: Forcing the model to predict a specific incorrect class

Diagram: Adversarial Attack Pipeline

```mermaid
flowchart LR
    originalImage["Original Image"] --> perturbGen["Perturbation Generator"]
    perturbGen --> perturbation["Adversarial Perturbation"]
    originalImage --> addPert["Addition"]
    perturbation --> addPert
    addPert --> advImage["Adversarial Image"]
    advImage --> targetModel["Target Model"]
    targetModel --> incorrectPred["Incorrect Prediction"]
    
    subgraph "Attack Methods"
        FGSM["FGSM"]
        onePixel["One-Pixel Attack"]
    end
    
    FGSM --> perturbGen
    onePixel --> perturbGen
```

Sources: adversary-attacks.md:17-42

### Adversarial Example Generation Methods

Two prominent methods for generating adversarial examples are covered in the course:

#### Fast Gradient Sign Method (FGSM)

FGSM creates adversarial examples by taking steps in the direction of the gradient of the loss function with respect to the input image:

```
adv_x = x + ε * sign(∇xJ(θ, x, y))
```

Where:
- `x` is the original image
- `ε` is a small constant controlling perturbation magnitude
- `∇xJ` is the gradient of the loss function with respect to the input
- `sign()` extracts the sign of each element in the gradient

Iterative implementation of FGSM:

```python
# Initialize adversarial example with original input image
x_adv = original_img
epsilon = 0.01  # Perturbation magnitude
epochs = 100

for i in range(epochs):
    # Calculate the gradient of loss w.r.t input
    with tf.GradientTape() as tape:
        tape.watch(x_adv)
        prediction = model(x_adv)
        loss = K.categorical_crossentropy(target, prediction[0])
    
    # Get the sign of the gradient
    grads = tape.gradient(loss, x_adv)
    delta = K.sign(grads[0])
    
    # Generate adversarial example
    x_adv = x_adv + epsilon*delta
    
    # Exit if model is fooled
    if pred != correct_label:
        break
```

#### One-Pixel Attack

The One-Pixel attack demonstrates that it's possible to fool deep learning models by modifying just a single pixel in an image. This attack uses differential evolution to find the optimal pixel to modify.

Diagram: Adversarial Example Generation

```mermaid
flowchart TD
    orig["Original Image"] --> |"FGSM"| fgsm["FGSM Process"]
    orig --> |"One-Pixel"| onePixel["One-Pixel Process"]
    
    subgraph "FGSM Process"
        calcGrad["Calculate Gradient w.r.t Input"]
        extractSign["Extract Sign of Gradient"]
        scaleEps["Scale by ε"]
        addToOrig["Add to Original Image"]
    end
    
    subgraph "One-Pixel Process"
        initPop["Initialize Population"]
        evalFit["Evaluate Fitness"]
        evolve["Evolve Population"]
        selectBest["Select Best Solution"]
    end
    
    calcGrad --> extractSign
    extractSign --> scaleEps
    scaleEps --> addToOrig
    
    initPop --> evalFit
    evalFit --> evolve
    evolve --> evalFit
    evalFit --> selectBest
    
    addToOrig --> advEx["Adversarial Example"]
    selectBest --> advEx
    
    advEx --> targetModel["Target Model"]
    targetModel --> wrongClass["Misclassification"]
```

Sources: adversary-attacks.md:44-128

### Defense Strategies

Several strategies can be employed to defend against adversarial attacks:

#### Adversarial Training

Adversarial training involves incorporating adversarial examples into the training process:

1. Generate adversarial examples using methods like FGSM
2. Include these examples in the training data
3. Train the model to correctly classify both original and adversarial examples

While effective against known attack methods, this approach may not generalize to novel attacks.

#### Defensive Distillation

Defensive distillation uses knowledge distillation to improve model robustness:

Diagram: Defensive Distillation Process

```mermaid
flowchart LR
    trainData["Training Data"] --> initModel["Initial Model F"]
    initModel --> softProbs["Soft Probability Vectors"]
    trainData --> distilledModel["Distilled Model F'"]
    softProbs --> distilledModel
    distilledModel --> robustModel["Robust Model for Inference"]
    
    subgraph "Temperature Parameter T"
        highT["High T during Training"]
        lowT["T=1 during Inference"]
    end
    
    highT --> initModel
    highT --> distilledModel
    lowT --> robustModel
```

Sources: adversary-attacks.md:155-178

#### Denoising Methods

Denoising methods remove adversarial perturbations from inputs:

Diagram: Denoising Block Architecture

```mermaid
flowchart TD
    input["Input Feature Map"] --> denoiseBlock["Denoising Block"]
    denoiseBlock --> output["Denoised Feature Map"]
    
    subgraph "Denoising Block"
        inputTheta["Input θ"] --> nonLocal["Non-local Means"]
        inputTheta --> bilat["Bilateral Filter"]
        inputTheta --> mean["Mean Filter"]
        inputTheta --> median["Median Filter"]
        
        nonLocal --> denoisedFeature["Denoised Feature"]
        bilat --> denoisedFeature
        mean --> denoisedFeature
        median --> denoisedFeature
    end
```

Sources: adversary-attacks.md:179-195, assets/denoising-block.png

## Neural Radiance Fields (NeRF)

Neural Radiance Fields (NeRF) is a technique for synthesizing novel views of complex scenes by optimizing a continuous volumetric scene function using a sparse set of input views.

### NeRF Architecture and Pipeline

NeRF represents a scene as a continuous function that maps from a 3D location and viewing direction to a color and volume density. This function is parameterized by a neural network.

Diagram: NeRF Architecture

```mermaid
flowchart LR
    input["Input Coordinates (x,y,z,θ,φ)"] --> posEnc["Positional Encoding"]
    posEnc --> mlp["MLP"]
    mlp --> split["Split Output"]
    split --> density["Volume Density σ"]
    split --> features["Feature Vector"]
    
    viewDir["View Direction (θ,φ)"] --> viewEnc["Directional Encoding"]
    viewEnc --> mlp2["MLP"]
    features --> mlp2
    mlp2 --> rgb["RGB Color"]
    
    density --> volRender["Volume Rendering"]
    rgb --> volRender
    volRender --> renderedPixel["Rendered Pixel"]
```

Diagram: NeRF Pipeline

```mermaid
flowchart TD
    inputViews["Input Views"] --> extractCam["Extract Camera Parameters"]
    inputViews --> sampleRays["Sample Rays"]
    
    sampleRays --> pointsOnRay["Sample Points along Rays"]
    pointsOnRay --> nerfMLP["NeRF MLP Network"]
    nerfMLP --> colorDensity["Color and Density Values"]
    colorDensity --> volRend["Volume Rendering"]
    volRend --> renderedView["Rendered Novel View"]
    
    renderedView --> lossCalc["Calculate Loss"]
    inputViews --> lossCalc
    lossCalc --> backProp["Backpropagation"]
    backProp --> nerfMLP
    
    subgraph "Inference"
        newCam["Novel Camera View"] --> genRays["Generate Rays"]
        genRays --> sampleNewRay["Sample Points on Rays"]
        sampleNewRay --> trainedNeRF["Trained NeRF"]
        trainedNeRF --> renderNovel["Render Novel View"]
    end
```

Sources: CS_231n__NeRF_write_up.pdf

### Applications of NeRF

Neural Radiance Fields have several applications in computer vision:

1. **Novel View Synthesis**: Generating new viewpoints of a scene from a limited set of input images
2. **3D Reconstruction**: Creating detailed 3D models from 2D images
3. **Scene Editing**: Modifying scene elements while maintaining physical consistency
4. **Relighting**: Changing lighting conditions of a scene realistically

## Other Advanced Topics

### Transfer Learning

Transfer learning involves taking a model trained on one task and adapting it for a different but related task. This is particularly useful in computer vision where models pretrained on large datasets like ImageNet can be fine-tuned for specific applications with limited data.

Diagram: Transfer Learning Pipeline

```mermaid
flowchart LR
    pretrainedModel["Pretrained Model (e.g., ResNet)"] --> freezeLayers["Freeze Base Layers"]
    freezeLayers --> addNewLayers["Add New Classification Layers"]
    addNewLayers --> finetune["Fine-tune on Target Dataset"]
    finetune --> targetModel["Target Task Model"]
    
    subgraph "Transfer Learning Approaches"
        featureExtraction["Feature Extraction"]
        finetuning["Fine-tuning"]
    end
    
    featureExtraction --> freezeLayers
    finetuning --> addNewLayers
```

### Self-Supervised Learning

Self-supervised learning enables models to learn useful representations from unlabeled data by creating artificial supervised tasks. In computer vision, these tasks might include predicting rotations, solving jigsaw puzzles, or inpainting missing parts of images.

Diagram: Self-Supervised Learning Approaches

```mermaid
flowchart TD
    unlabeledData["Unlabeled Images"] --> pretext["Pretext Tasks"]
    pretext --> learnRep["Learn Representations"]
    learnRep --> downTask["Downstream Tasks"]
    
    subgraph "Pretext Tasks"
        rotation["Rotation Prediction"]
        colorization["Colorization"]
        jigsaw["Jigsaw Puzzles"]
        inpainting["Image Inpainting"]
        contrastive["Contrastive Learning"]
    end
    
    subgraph "Downstream Tasks"
        classification["Classification"]
        detection["Object Detection"]
        segmentation["Segmentation"]
    end
    
    rotation --> learnRep
    colorization --> learnRep
    jigsaw --> learnRep
    inpainting --> learnRep
    contrastive --> learnRep
    
    learnRep --> classification
    learnRep --> detection
    learnRep --> segmentation
```

### Style Transfer

Style transfer is a technique that renders the semantic content of one image in the style of another image. This is typically achieved using convolutional neural networks that separate content and style representations.

Diagram: Neural Style Transfer

```mermaid
flowchart LR
    contentImg["Content Image"] --> featureExtractor["CNN Feature Extractor"]
    styleImg["Style Image"] --> featureExtractor
    
    featureExtractor --> contentFeatures["Content Features"]
    featureExtractor --> styleFeatures["Style Features (Gram Matrices)"]
    
    contentFeatures --> lossCalc["Loss Calculation"]
    styleFeatures --> lossCalc
    
    generatedImg["Generated Image"] --> featureExtractor
    lossCalc --> updateImg["Update Generated Image"]
    updateImg --> generatedImg
```

### Generative Adversarial Networks (GANs)

GANs consist of two competing networks: a generator that creates synthetic data and a discriminator that distinguishes between real and fake data. Through adversarial training, GANs can generate highly realistic images.

Diagram: GAN Architecture

```mermaid
flowchart TD
    noise["Random Noise"] --> generator["Generator"]
    generator --> fakeImages["Fake Images"]
    fakeImages --> discriminator["Discriminator"]
    realImages["Real Images"] --> discriminator
    discriminator --> realFake["Real/Fake Classification"]
    
    realFake --> genLoss["Generator Loss"]
    realFake --> discLoss["Discriminator Loss"]
    
    genLoss --> updateGen["Update Generator"]
    discLoss --> updateDisc["Update Discriminator"]
    
    updateGen --> generator
    updateDisc --> discriminator
```

These advanced topics represent the cutting edge of computer vision research and demonstrate how deep learning techniques can be applied to increasingly complex visual tasks.

---

# Page: Assignments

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

# Page: Assignment 1: Image Classification

# Assignment 1: Image Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assignments/2017/assignment1.md](assignments/2017/assignment1.md)
- [assignments/2017/assignment3.md](assignments/2017/assignment3.md)
- [assignments/2018/assignment1.md](assignments/2018/assignment1.md)
- [assignments/2018/assignment2.md](assignments/2018/assignment2.md)
- [assignments/2018/assignment3.md](assignments/2018/assignment3.md)
- [assignments/2018/spring1718_assignment3.zip](assignments/2018/spring1718_assignment3.zip)
- [assignments/2018/spring1718_assignment3_v2.zip](assignments/2018/spring1718_assignment3_v2.zip)
- [assignments/2020/assignment1.md](assignments/2020/assignment1.md)
- [assignments/2022/assignment1.md](assignments/2022/assignment1.md)
- [assignments/2022/assignment1_colab.zip](assignments/2022/assignment1_colab.zip)

</details>



## Purpose and Scope

This document details Assignment 1 of CS231n, which implements a basic image classification pipeline using various algorithms to classify images in the CIFAR-10 dataset. The assignment covers implementing k-Nearest Neighbor (kNN), Support Vector Machine (SVM), Softmax classifier, and a Two-Layer Neural Network from scratch, along with exploring higher-level image representations. For more advanced neural networks, see [Assignment 2: Neural Networks](#3.2).

## Assignment Structure and Components

The assignment consists of five components, each implemented in a separate Jupyter notebook:

```mermaid
graph TD
    A1["Assignment 1: Image Classification"] --> KNN["Q1: k-Nearest Neighbor"]
    A1 --> SVM["Q2: Support Vector Machine"]
    A1 --> Softmax["Q3: Softmax Classifier"]
    A1 --> TwoLayer["Q4: Two-Layer Neural Network"]
    A1 --> Features["Q5: Higher-Level Features"]
    
    KNN --> KNNImpl["KNearestNeighbor class"]
    SVM --> SVMImpl["LinearSVM class"]
    Softmax --> SoftmaxImpl["Softmax class"]
    TwoLayer --> NNImpl["TwoLayerNet class"]
    
    KNNImpl --> CIFAR["CIFAR-10 Dataset"]
    SVMImpl --> CIFAR
    SoftmaxImpl --> CIFAR
    NNImpl --> CIFAR
    Features --> CIFAR
```

Sources:
- [assignments/2022/assignment1.md:14-19]()
- [assignments/2018/assignment1.md:47-65]()
- [assignments/2017/assignment1.md:78-95]()

## Setup and Environment

The assignment provides two options for setup:

1. **Google Colaboratory (Recommended)**:
   - Download starter code and upload to Google Drive
   - Open notebooks with Colab
   - Execute code to download CIFAR-10 dataset automatically

2. **Local Development**:
   - Download starter code
   - Create a Python virtual environment
   - Install dependencies
   - Run script to download CIFAR-10 dataset

```bash
# For local setup
cd assignment1
virtualenv -p python3 .env
source .env/bin/activate
pip install -r requirements.txt
cd cs231n/datasets
./get_datasets.sh
```

```mermaid
graph TD
    Start["Setup Assignment"] --> Choose["Choose Environment"]
    Choose --> Local["Local Development"]
    Choose --> Colab["Google Colaboratory"]
    
    Local --> VirtualEnv["Create Virtual Environment"]
    VirtualEnv --> InstallDeps["Install Dependencies"]
    InstallDeps --> DownData["Download CIFAR-10 Dataset"]
    DownData --> StartJup["Start Jupyter Notebook"]
    
    Colab --> Upload["Upload to Google Drive"]
    Upload --> OpenColab["Open Notebooks in Colab"]
    OpenColab --> MountDrive["Mount Google Drive"]
    MountDrive --> AutoDown["Auto-Download Dataset"]
```

Sources:
- [assignments/2022/assignment1.md:21-29]()
- [assignments/2020/assignment1.md:44-88]()
- [assignments/2017/assignment1.md:20-65]()

## Q1: k-Nearest Neighbor Classifier

The kNN classifier assigns labels to test images based on the majority vote of their k closest training examples. The implementation is contained in `knn.ipynb` and `cs231n/classifiers/k_nearest_neighbor.py`.

### Key Implementation Components:

| Method | Purpose |
|--------|---------|
| `compute_distances_two_loops` | Compute L2 distances using nested Python loops |
| `compute_distances_one_loop` | Compute L2 distances with single loop and vectorization |
| `compute_distances_no_loops` | Fully vectorized L2 distance computation |
| `predict_labels` | Predict labels based on k nearest neighbors' majority vote |

The implementation demonstrates vectorization techniques with NumPy that significantly improve computational efficiency:

```mermaid
graph TD
    Train["Training Images (N×D)"] --> Dist["Distance Computation Methods"]
    Test["Test Image (1×D)"] --> Dist
    
    Dist --> TwoLoops["compute_distances_two_loops"]
    Dist --> OneLoop["compute_distances_one_loop"]
    Dist --> NoLoops["compute_distances_no_loops"]
    
    TwoLoops --> |"Dists Matrix (Num_test×Num_train)"| PredLabels["predict_labels"]
    OneLoop --> |"Dists Matrix (Num_test×Num_train)"| PredLabels
    NoLoops --> |"Dists Matrix (Num_test×Num_train)"| PredLabels
    
    PredLabels --> |"k, distances"| TopK["Find Top-k Nearest"]
    TopK --> MajVote["Majority Vote"]
    MajVote --> Pred["Predicted Labels"]
```

Sources:
- [assignments/2022/assignment1.md:45-47]()
- [assignments/2018/assignment1.md:48-50]()
- [assignments/2017/assignment1.md:78-80]()
- [assignments/2018/assignment1.md:48-50]()
- [assignments/2020/assignment1.md:90-92]()

## Q2: Support Vector Machine

The SVM component implements a linear multiclass Support Vector Machine for image classification in `svm.ipynb`. The implementation relies on two key files:

- `cs231n/classifiers/linear_svm.py`: Contains the loss and gradient computation functions
- `cs231n/classifiers/linear_classifier.py`: Provides the `LinearSVM` class that handles training and prediction

### Key Implementation Components:

1. `svm_loss_naive`: Compute the SVM loss with explicit loops
2. `svm_loss_vectorized`: Vectorized SVM loss and gradient computation
3. `LinearSVM.train`: Training loop using stochastic gradient descent (SGD)
4. `LinearSVM.predict`: Predict labels for new data

```mermaid
graph LR
    X["Input Images (N×D)"] --> |"W weights (D×C)"| Scores["Class Scores (N×C)"]
    Scores --> SVMLoss["SVM Loss Computation"]
    SVMLoss --> |"loss_val, dW"| GradDescent["Gradient Descent Update"]
    GradDescent --> |"Updated W"| Scores
    
    subgraph "SVM Loss Function (svm_loss_vectorized)"
    SVMLoss --> Margins["Compute Margins = scores - correct_scores + delta"]
    Margins --> |"max(0, margins)"| HingeLoss["Compute Hinge Loss"]
    HingeLoss --> RegLoss["Add Regularization (0.5*reg*W^2)"]
    end
```

Sources:
- [assignments/2022/assignment1.md:49-51]()
- [assignments/2018/assignment1.md:52-54]()
- [assignments/2020/assignment1.md:94-96]()
- [assignments/2017/assignment1.md:82-84]()

## Q3: Softmax Classifier

The Softmax classifier interprets scores as unnormalized log probabilities and minimizes the cross-entropy loss. The implementation is in `softmax.ipynb` and relies on:

- `cs231n/classifiers/softmax.py`: Contains loss and gradient computation functions
- `cs231n/classifiers/linear_classifier.py`: Provides the `Softmax` class that handles training and prediction

### Key Implementation Components:

1. `softmax_loss_naive`: Compute the softmax loss with explicit loops
2. `softmax_loss_vectorized`: Vectorized softmax loss and gradient computation
3. `Softmax.train`: Training loop using stochastic gradient descent
4. `Softmax.predict`: Predict labels for new data

```mermaid
graph TD
    X["Input Images (N×D)"] --> |"W weights (D×C)"| Scores["Class Scores (N×C)"]
    Scores --> Stable["Numerical Stability (Subtract max)"]
    Stable --> Exp["Exponentiate Scores"]
    Exp --> Norm["Normalize (Divide by Sum)"]
    Norm --> Probs["Class Probabilities"]
    Probs --> CELoss["Cross-Entropy Loss"]
    CELoss --> |"loss_val, dW"| Update["Weight Update"]
    Update --> |"Updated W"| Scores
```

Sources:
- [assignments/2022/assignment1.md:53-55]()
- [assignments/2018/assignment1.md:56-58]()
- [assignments/2020/assignment1.md:98-100]()
- [assignments/2017/assignment1.md:86-88]()

## Q4: Two-Layer Neural Network

The Two-Layer Neural Network extends linear classifiers by introducing a hidden layer with a ReLU activation function. The implementation is in `two_layer_net.ipynb` and primarily uses:

- `cs231n/classifiers/fc_net.py`: Contains the `TwoLayerNet` class

### Key Implementation Components:

1. `TwoLayerNet.__init__`: Initialize weights and parameters
2. `TwoLayerNet.loss`: Compute forward pass, loss, and gradients (backpropagation)
3. `TwoLayerNet.train`: Training loop with SGD and optional momentum
4. `TwoLayerNet.predict`: Predict labels for new data

```mermaid
graph TD
    X["Input (N×D)"] --> |"W1 (D×H)"| H1["Hidden Layer (N×H)"]
    H1 --> |"ReLU"| H1Act["Activated Hidden (N×H)"]
    H1Act --> |"W2 (H×C)"| Scores["Scores (N×C)"]
    Scores --> |"Softmax"| Probs["Probabilities (N×C)"]
    Probs --> Loss["Cross-Entropy Loss"]
    
    Loss --> |"dscores"| BackProp["Backpropagation"]
    BackProp --> |"dW2, db2"| UpdateW2["Update W2, b2"]
    BackProp --> |"dh_relu"| dRelu["Gradient through ReLU"]
    dRelu --> |"dW1, db1"| UpdateW1["Update W1, b1"]
    
    UpdateW1 --> |"New W1, b1"| H1
    UpdateW2 --> |"New W2, b2"| Scores
```

Sources:
- [assignments/2022/assignment1.md:57-59]()
- [assignments/2018/assignment1.md:60-61]()
- [assignments/2020/assignment1.md:102-104]()
- [assignments/2017/assignment1.md:90-91]()

## Q5: Higher Level Representations: Image Features

This component explores using better feature representations than raw pixels for image classification. The implementation is in `features.ipynb` and uses:

- `cs231n/features.py`: Contains functions for feature extraction

### Key Implementation Components:

1. `color_histogram_hsv`: Extract color histograms from images
2. `hog_feature`: Extract Histogram of Oriented Gradients features
3. Training classifiers on these features and comparing performance

```mermaid
graph TD
    Image["Input Image (32×32×3)"] --> Extract["Feature Extraction"]
    
    Extract --> |"3072 features"| Raw["get_tiny_images()"]
    Extract --> |"~100-300 features"| Color["color_histogram_hsv()"]
    Extract --> |"~100-500 features"| HOG["hog_feature()"]
    
    Raw --> Train["Classifier Training"]
    Color --> Train
    HOG --> Train
    
    Train --> |"SVM/Softmax"| Models["Trained Models"]
    Models --> Evaluate["Evaluation on Test Set"]
    Evaluate --> Compare["Performance Comparison"]
```

Sources:
- [assignments/2022/assignment1.md:61-64]()
- [assignments/2018/assignment1.md:63-65]()
- [assignments/2020/assignment1.md:106-109]()
- [assignments/2017/assignment1.md:93-95]()

## Data Flow in Assignment 1

The overall data flow and experimentation pipeline in this assignment follows this pattern:

```mermaid
graph TD
    CIFAR["CIFAR-10 Dataset (60,000 images)"] --> Split["Data Split"]
    Split --> Train["Training Set (49,000 images)"]
    Split --> Val["Validation Set (1,000 images)"]
    Split --> Test["Test Set (10,000 images)"]
    
    Train --> |"X_train, y_train"| FeatureExt["Feature Extraction"]
    FeatureExt --> |"Raw Pixels/Color Histogram/HOG"| ClassTrain["Classifier Training"]
    
    ClassTrain --> |"KNN"| KNNModel["KNearestNeighbor"]
    ClassTrain --> |"SVM"| SVMModel["LinearSVM"]
    ClassTrain --> |"Softmax"| SoftmaxModel["Softmax"]
    ClassTrain --> |"Neural Net"| NNModel["TwoLayerNet"]
    
    Val --> |"X_val, y_val"| Tune["Hyperparameter Tuning"]
    Tune --> KNNModel
    Tune --> SVMModel
    Tune --> SoftmaxModel
    Tune --> NNModel
    
    Test --> |"X_test, y_test"| TestEval["Performance Evaluation"]
    KNNModel --> TestEval
    SVMModel --> TestEval
    SoftmaxModel --> TestEval
    NNModel --> TestEval
```

Sources:
- [assignments/2022/assignment1.md:32-43]()
- [assignments/2018/assignment1.md:8-18]()
- [assignments/2017/assignment1.md:8-18]()
- [assignments/2020/assignment1.md:30-42]()

## Submission Process

To submit the assignment:

1. Complete all Jupyter notebooks with visible outputs
2. For Google Colab users:
   - Run `collect_submission.ipynb` to generate `a1_code_submission.zip` and PDF
   - Download both files

3. For local development users:
   - Run `bash collectSubmission.sh` to generate `assignment1.zip` and PDF

4. Submit both the zip file and PDF through the course submission system (Canvas or Gradescope)

Sources:
- [assignments/2022/assignment1.md:66-86]()
- [assignments/2020/assignment1.md:111-132]()
- [assignments/2017/assignment1.md:73-76]()

---

# Page: Assignment 2: Neural Networks

# Assignment 2: Neural Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/google-cloud-instance-gpus.png](assets/google-cloud-instance-gpus.png)
- [assignments/2017/assignment2.md](assignments/2017/assignment2.md)
- [assignments/2020/assignment2.md](assignments/2020/assignment2.md)
- [assignments/2020/assignment2_colab.zip](assignments/2020/assignment2_colab.zip)
- [assignments/2020/assignment2_jupyter.zip](assignments/2020/assignment2_jupyter.zip)
- [assignments/2023/assignment2.md](assignments/2023/assignment2.md)
- [assignments/2023/assignment2_colab.zip](assignments/2023/assignment2_colab.zip)

</details>



## Purpose and Scope

This document details Assignment 2 of the CS231n course, which focuses on implementing and training neural networks for computer vision tasks. The assignment covers fundamental concepts in deep learning including fully-connected networks, backpropagation, optimization techniques, regularization methods, and convolutional neural networks. It builds upon the image classification techniques introduced in [Assignment 1: Image Classification](#3.1) and prepares students for the advanced techniques covered in [Assignment 3: Advanced Techniques](#3.3).

Sources: [assignments/2023/assignment2.md:32-43](), [assignments/2017/assignment2.md:8-21]()

## Assignment Structure and Objectives

This assignment consists of five main components:

1. **Fully-connected Neural Networks**: Implementing modular layers and update rules
2. **Batch Normalization**: Implementing and using batch normalization techniques
3. **Dropout**: Exploring regularization through dropout
4. **Convolutional Networks**: Implementing convolutional network layers
5. **PyTorch/TensorFlow on CIFAR-10**: Using a modern deep learning framework

### Learning Objectives

```mermaid
graph TD
    A["Assignment 2: Neural Networks"] --> B["Understanding Neural Networks"]
    A --> C["Implementing Backpropagation"]
    A --> D["Implementing Update Rules"]
    A --> E["Implementing Regularization"]
    A --> F["Understanding Convolutional Networks"]
    A --> G["Practicing with Deep Learning Frameworks"]
    
    B --> B1["Layered Architectures"]
    B --> B2["Forward Pass"]
    
    C --> C1["Vectorized Implementation"]
    C --> C2["Gradient Flow"]
    
    D --> D1["SGD"]
    D --> D2["SGD+Momentum"]
    D --> D3["RMSProp"]
    D --> D4["Adam"]
    
    E --> E1["Batch Normalization"]
    E --> E2["Layer Normalization"]
    E --> E3["Dropout"]
    
    F --> F1["Conv Layers"]
    F --> F2["Pooling Layers"]
    
    G --> G1["PyTorch"]
    G --> G2["Framework Fundamentals"]
```

Sources: [assignments/2023/assignment2.md:32-43](), [assignments/2020/assignment2.md:30-40]()

## Assignment Components

### Q1: Fully-connected Neural Networks

In the `FullyConnectedNets.ipynb` notebook, students implement fully-connected neural networks of arbitrary depth using a modular layer design. This approach allows for easy construction of complex network architectures by combining simple building blocks.

```mermaid
graph TD
    Input["Input Layer"] --> FC1["Fully-Connected Layer 1"]
    FC1 --> ReLU1["ReLU Activation"]
    ReLU1 --> FC2["Fully-Connected Layer 2"]
    FC2 --> ReLU2["ReLU Activation"]
    ReLU2 --> FCOutput["Fully-Connected Output Layer"]
    FCOutput --> Loss["Loss Function"]
    
    subgraph "Layer Components"
        FC["FullyConnectedLayer"] --> |"forward"| FW["W·x + b"]
        FC --> |"backward"| BW["Gradient Computation"]
        
        UP["Update Rules"] --> |"implements"| SGD["SGD"]
        UP --> |"implements"| MOM["Momentum"]
        UP --> |"implements"| RMS["RMSProp"]
        UP --> |"implements"| AD["Adam"]
    end
```

The implementation follows an object-oriented approach with:

1. A **base layer class** that defines the interface for all layers
2. **Specific layer implementations** (like FullyConnectedLayer, ReLULayer)
3. **Network class** that combines layers
4. **Update rule implementations** for optimizing parameters

Students implement several optimization techniques:
- Vanilla Stochastic Gradient Descent (SGD)
- SGD with Momentum
- RMSProp
- Adam

Sources: [assignments/2023/assignment2.md:45-49](), [assignments/2017/assignment2.md:100-105]()

### Q2: Batch Normalization

The `BatchNormalization.ipynb` notebook focuses on implementing batch normalization to improve the training of deep neural networks. Batch normalization helps address the internal covariate shift problem by normalizing layer inputs, which leads to faster and more stable training.

```mermaid
graph TD
    FC1["Fully-Connected Layer"] --> BN["Batch Normalization Layer"]
    BN --> RELU["ReLU Activation"]
    RELU --> FC2["Next Layer"]
    
    subgraph "Batch Normalization Process"
        I["Input x"] --> M["Compute Mean μ"]
        I --> V["Compute Variance σ²"]
        M --> N["Normalize: x̂ = (x-μ)/√(σ²+ε)"]
        V --> N
        N --> S["Scale and Shift: γx̂+β"]
    end
    
    subgraph "Training vs Testing"
        TR["Training"] --> |"Use batch statistics"| BS["Batch μ, σ²"]
        TE["Testing"] --> |"Use running statistics"| RS["Running μ, σ²"]
    end
```

The implementation involves:
1. **Forward pass**: Normalizing inputs with batch statistics and applying scale and shift parameters
2. **Backward pass**: Computing gradients with respect to input and parameters
3. **Training vs. inference**: Tracking running statistics for inference time
4. **Layer Normalization**: An alternative normalization method that operates across features instead of batch samples

Students observe how batch normalization:
- Accelerates training by allowing higher learning rates
- Reduces sensitivity to initialization
- Acts as a form of regularization

Sources: [assignments/2023/assignment2.md:52-53](), [assignments/2017/assignment2.md:107-109]()

### Q3: Dropout

The `Dropout.ipynb` notebook explores dropout, a powerful regularization technique that helps prevent overfitting in neural networks. 

```mermaid
graph TD
    subgraph "Network with Dropout"
        I["Input Layer"] --> FC1["Fully-Connected Layer 1"]
        FC1 --> D1["Dropout Layer (p=0.5)"]
        D1 --> FC2["Fully-Connected Layer 2"]
        FC2 --> D2["Dropout Layer (p=0.5)"]
        D2 --> O["Output Layer"]
    end
    
    subgraph "Dropout Operation"
        X["Input x"] --> M["Generate Mask (with probability p)"]
        M --> A["Apply Mask: x * mask"]
        A --> S["Scale: x * mask / (1-p)"]
        S --> OUT["Forward Output"]
        
        BACK["Backward Input"] --> MASKB["Apply Same Mask"]
        MASKB --> SCALEB["Scale: grad * mask / (1-p)"]
        SCALEB --> OUTB["Backward Output"]
    end
```

Key implementation aspects include:
1. **Training time behavior**: Randomly setting neural activations to zero
2. **Test time behavior**: No dropout (or equivalently scaling activations)
3. **Inverted dropout**: Scaling during training vs. test time
4. **Effects of different dropout probabilities**

Students investigate how dropout:
- Helps prevent co-adaptation of neurons
- Functions as an implicit ensemble method
- Works together with other regularization techniques
- Affects network performance with different dropout rates

Sources: [assignments/2023/assignment2.md:56-57](), [assignments/2017/assignment2.md:112-114]()

### Q4: Convolutional Networks

In the `ConvolutionalNetworks.ipynb` notebook, students implement convolutional neural network (CNN) layers, which are specialized for processing grid-like data such as images.

```mermaid
graph LR
    subgraph "CNN Architecture"
        I["Input Image"] --> C1["Conv Layer"]
        C1 --> P1["Pooling Layer"]
        P1 --> C2["Conv Layer"]
        C2 --> P2["Pooling Layer"]
        P2 --> FC["Fully-Connected Layer"]
        FC --> O["Output (Class Scores)"]
    end
    
    subgraph "Convolutional Layer"
        CI["Input"] --> IM["im2col Transformation"]
        IM --> CONV["Matrix Multiplication"]
        CONV --> RES["Reshape Result"]
        RES --> CO["Output Feature Maps"]
    end
    
    subgraph "Pooling Layer"
        PI["Input Feature Maps"] --> POOL["Max/Average Pooling"]
        POOL --> PO["Downsampled Feature Maps"]
    end
```

Students implement:
1. **Convolutional layers** with:
   - Spatial convolution operation
   - Different stride and padding configurations
   - Efficient implementation using `im2col`
2. **Pooling layers**:
   - Max pooling
   - Average pooling
3. **Spatial batch normalization** for convolutional layers

The implementation leverages both:
- A direct (naive) approach for pedagogical clarity
- A more efficient approach using `im2col` transformation for practical performance

The convolutional networks provide hierarchical feature extraction that captures local patterns in images, offering significant advantages over fully-connected networks for visual recognition tasks.

Sources: [assignments/2023/assignment2.md:60-61](), [assignments/2017/assignment2.md:115-116]()

### Q5: PyTorch/TensorFlow on CIFAR-10

The final part of the assignment (`PyTorch.ipynb` or `TensorFlow.ipynb`) introduces students to modern deep learning frameworks. Students implement a convolutional neural network using either PyTorch or TensorFlow to classify images in the CIFAR-10 dataset.

```mermaid
graph TD
    subgraph "Framework Implementation Flow"
        D["CIFAR-10 Dataset"] --> DL["DataLoader"]
        DL --> M["Model Definition"]
        M --> T["Training Loop"]
        T --> E["Evaluation"]
        E --> VIZ["Visualization"]
    end
    
    subgraph "PyTorch Model Components"
        MOD["nn.Module"] --> CONV["nn.Conv2d"]
        MOD --> POOL["nn.MaxPool2d"]
        MOD --> FC["nn.Linear"]
        MOD --> BN["nn.BatchNorm2d"]
        MOD --> ACT["nn.ReLU/nn.Sigmoid"]
        
        OPT["Optimizers"] --> SGDO["optim.SGD"]
        OPT --> ADAMO["optim.Adam"]
    end
```

Key aspects of this component:
1. **Framework fundamentals**:
   - Tensor operations
   - Automatic differentiation
   - Dataset handling and data loading
2. **Model definition and training**:
   - Creating a CNN architecture
   - Defining loss functions and optimizers
   - Implementing training and evaluation loops
3. **Performance optimization**:
   - Hyperparameter tuning
   - Learning rate scheduling
   - Data augmentation

This part bridges the gap between implementing algorithms from scratch (as in earlier parts) and using production-ready tools for deep learning research and applications.

Sources: [assignments/2023/assignment2.md:64-67](), [assignments/2017/assignment2.md:118-122]()

## Implementation Details

### Neural Network Architecture

The implementation follows an object-oriented design with a modular approach to building neural networks:

```mermaid
classDiagram
    class Layer {
        +forward(x, mode)
        +backward(dout)
        +update_params(learning_rate)
    }
    
    class FCLayer {
        -weights
        -biases
        -cache
        +forward(x, mode)
        +backward(dout)
        +update_params(learning_rate)
    }
    
    class ReLULayer {
        -cache
        +forward(x, mode)
        +backward(dout)
    }
    
    class BatchNormLayer {
        -gamma
        -beta
        -running_mean
        -running_var
        -cache
        +forward(x, mode)
        +backward(dout)
        +update_params(learning_rate)
    }
    
    class DropoutLayer {
        -p
        -cache
        +forward(x, mode)
        +backward(dout)
    }
    
    class ConvLayer {
        -filters
        -biases
        -stride
        -pad
        -cache
        +forward(x, mode)
        +backward(dout)
        +update_params(learning_rate)
    }
    
    class MaxPoolLayer {
        -height
        -width
        -stride
        -cache
        +forward(x, mode)
        +backward(dout)
    }
    
    Layer <|-- FCLayer
    Layer <|-- ReLULayer
    Layer <|-- BatchNormLayer
    Layer <|-- DropoutLayer
    Layer <|-- ConvLayer
    Layer <|-- MaxPoolLayer
```

The core of the implementation is in the following files:
- `layers.py`: Contains implementations of individual layer types
- `layer_utils.py`: Convenience functions combining multiple layers
- `optim.py`: Different optimization algorithms
- `fast_layers.py`: Efficient implementations of forward and backward passes
- `classifiers/fc_net.py`: Fully-connected network implementation
- `classifiers/cnn.py`: Convolutional network implementation

Sources: [assignments/2023/assignment2_colab.zip]()

### Core Layer Implementations

The neural network implementation relies on several key layer types:

#### 1. Fully-Connected Layer

Implements an affine transformation: `y = Wx + b`

- **Forward pass**: Computes output using weights and biases
- **Backward pass**: Computes gradients for input, weights, and biases

#### 2. ReLU Activation

Implements the Rectified Linear Unit: `f(x) = max(0, x)`

- **Forward pass**: Applies element-wise ReLU operation
- **Backward pass**: Passes gradient only through positive inputs

#### 3. Batch Normalization

Normalizes activations to have specific mean and variance

- **Forward pass**: Normalizes, scales, and shifts the input
- **Backward pass**: Computes gradients for input, scale, and shift parameters
- **During training**: Uses batch statistics and updates running statistics
- **During inference**: Uses running statistics

#### 4. Dropout

Randomly sets a portion of inputs to zero

- **Forward pass**: Applies binary mask with probability p
- **Backward pass**: Passes gradient only through unmasked inputs
- **Training vs. inference**: Active only during training

#### 5. Convolutional Layer

Applies filters to input data using the convolution operation

- **Forward pass**: Computes convolution using im2col for efficiency
- **Backward pass**: Computes gradients for input, filters, and biases

#### 6. Pooling Layer

Reduces spatial dimensions using max or average pooling

- **Forward pass**: Computes pooling operation
- **Backward pass**: Routes gradients to appropriate input locations

Sources: [assignments/2023/assignment2_colab.zip]()

### Optimization Algorithms

The assignment implements several optimization algorithms for neural network training:

```mermaid
graph TD
    subgraph "Update Rules"
        SGD["Vanilla SGD: <br/> θ = θ - learning_rate * dθ"]
        MOM["SGD + Momentum: <br/> v = μ*v - learning_rate*dθ <br/> θ = θ + v"]
        RMS["RMSProp: <br/> cache = decay_rate*cache + (1-decay_rate)*(dθ)² <br/> θ = θ - learning_rate*dθ/√(cache+ε)"]
        ADAM["Adam: <br/> m = β₁*m + (1-β₁)*dθ <br/> v = β₂*v + (1-β₂)*(dθ)² <br/> θ = θ - learning_rate*m/√(v+ε)"]
    end
```

Each optimizer maintains its own state and implements an `update` method that takes parameters and gradients as input and performs the update in-place.

Sources: [assignments/2023/assignment2_colab.zip]()

## Data Flow and Dependencies

The assignment has specific data flows and dependencies between components:

```mermaid
flowchart TD
    Dataset["CIFAR-10 Dataset"] --> DataLoader["Data Loader"]
    DataLoader --> NN["Neural Network"]
    
    subgraph "Neural Network Training"
        NN --> |"Forward Pass"| Loss["Loss Computation"]
        Loss --> |"Backward Pass"| Gradients["Gradient Computation"]
        Gradients --> |"Update"| Optimizer["Optimizer"]
        Optimizer --> |"Update Parameters"| NN
    end
    
    NN --> |"Inference"| Predictions["Predictions"]
    Predictions --> Evaluation["Evaluation Metrics"]
```

The assignment requires students to:
1. Load and preprocess the CIFAR-10 dataset
2. Define neural network architectures with appropriate layers
3. Implement forward and backward passes for each layer
4. Implement optimization algorithms
5. Train networks and evaluate performance

Sources: [assignments/2023/assignment2.md](), [assignments/2017/assignment2.md]()

## Assignment Workflow

The typical workflow for completing the assignment involves:

1. **Understanding the theoretical foundations** of neural networks, backpropagation, and convolutional networks
2. **Implementing the core components** including layers and optimizers
3. **Debugging implementations** using numeric gradient checking
4. **Training and evaluating models** on the CIFAR-10 dataset
5. **Experimenting with hyperparameters** to improve performance
6. **Analyzing results** to understand the effects of different techniques

Students are expected to:
- Implement components from scratch to gain deep understanding
- Test implementations against reference solutions
- Visualize and analyze results
- Document insights and observations

Sources: [assignments/2023/assignment2.md:70-87](), [assignments/2017/assignment2.md:95-129]()

## Computing Requirements

The assignment has specific computing requirements, particularly for the convolutional network and framework components:

- **CPU-only environment** is sufficient for most components (Q1-Q3)
- **GPU acceleration** is recommended for the convolutional network (Q4) and framework (Q5) components
- **Google Colab** is suggested as a convenient environment with GPU support

When using a GPU, typical training times can be reduced from hours to minutes, especially for the convolutional network implementation.

Sources: [assignments/2017/assignment2.md:32-33](), [assignments/2023/assignment2.md:22-31]()

## Submission Requirements

The completed assignment submission includes:
- Implemented code files (.py)
- Completed notebook files (.ipynb)
- A PDF document with all notebook outputs

The submission process involves:
1. Running the provided collection script (`collectSubmission.sh` or `collect_submission.ipynb`)
2. Uploading the generated files to the course submission system

Sources: [assignments/2023/assignment2.md:69-88](), [assignments/2017/assignment2.md:96-99]()

---

# Page: Assignment 3: Advanced Techniques

# Assignment 3: Advanced Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assignments/2021/assignment3.md](assignments/2021/assignment3.md)
- [assignments/2021/assignment3_colab.zip](assignments/2021/assignment3_colab.zip)
- [assignments/2022/assignment3.md](assignments/2022/assignment3.md)
- [assignments/2022/assignment3_colab.zip](assignments/2022/assignment3_colab.zip)
- [assignments/2024/assignment3.md](assignments/2024/assignment3.md)
- [assignments/2024/assignment3_colab.zip](assignments/2024/assignment3_colab.zip)

</details>



This document provides a technical overview of Assignment 3 in the CS231n course. This assignment focuses on advanced deep learning techniques beyond standard image classification, including sequence modeling for image captioning, generative models, and self-supervised learning approaches. Students implement these techniques in PyTorch through a series of Jupyter notebooks.

## Purpose and Goals

Assignment 3 builds upon the foundational concepts covered in earlier assignments by introducing more sophisticated neural network architectures and training methodologies. The primary goals are to:

1. Implement and understand sequence models (RNNs and Transformers) for image captioning
2. Learn how to train generative adversarial networks to produce realistic images
3. Explore self-supervised learning techniques to improve image classification with limited labeled data
4. Gain practical experience implementing these advanced techniques in PyTorch

Sources: [assignments/2024/assignment3.md:33-43]()

## Assignment Structure

The following diagram shows the main components of Assignment 3 and their relationships:

```mermaid
graph TD
    A3["Assignment 3: Advanced Techniques"] --> RNN["1. Image Captioning with RNNs"]
    A3 --> TR["2. Image Captioning with Transformers"]
    A3 --> GAN["3. Generative Adversarial Networks"]
    A3 --> SSL["4. Self-Supervised Learning"]
    A3 --> LSTM["Extra Credit: Image Captioning with LSTMs"]
    
    RNN --> RNN_NB["RNN_Captioning.ipynb"]
    TR --> TR_NB["Transformer_Captioning.ipynb"]
    GAN --> GAN_NB["Generative_Adversarial_Networks.ipynb"]
    SSL --> SSL_NB["Self_Supervised_Learning.ipynb"]
    LSTM --> LSTM_NB["LSTM_Captioning.ipynb"]
```

Sources: [assignments/2024/assignment3.md:45-63]()

## 1. Image Captioning with RNNs

The first component of Assignment 3 involves implementing vanilla recurrent neural networks (RNNs) and applying them to image captioning on the COCO dataset. Image captioning combines computer vision and natural language processing to generate textual descriptions of images.

### RNN Captioning Architecture

```mermaid
graph TD
    subgraph "RNN Captioning Pipeline"
        Img["COCO Image"] --> CNNFeat["CNN Feature Extractor"]
        CNNFeat --> Features["image_features"]
        Features --> CaptioningRNN["CaptioningRNN class"]
        
        CaptioningRNN --> WordEmbed["word_embedding layer"]
        WordEmbed --> RNNCell["rnn_step_forward"]
        
        RNNCell --> Temporal["temporal_affine_forward"]
        Temporal --> Softmax["softmax_loss"]
        
        subgraph "Inference"
            CaptioningRNN --> Sample["sample_caption method"]
            Sample --> Output["Generated Caption"]
        end
    end
```

### Implementation Details

The RNN captioning implementation consists of these key components:

1. **Feature Extraction**: A pre-trained CNN (typically ResNet) extracts visual features from input images.

2. **CaptioningRNN Class**: The main class that orchestrates the image captioning process:
   - Takes image features and caption sequences as input
   - Embeds words into vector representations
   - Processes the embedded words through the RNN
   - Outputs probabilities for the next word in the sequence

3. **RNN Forward/Backward Pass**:
   - `rnn_step_forward`: Implements a single time step of a vanilla RNN
   - `rnn_step_backward`: Computes gradients for backpropagation
   - These functions maintain and update the hidden state of the RNN

4. **Temporal Operations**:
   - `temporal_affine_forward`: Projects RNN outputs to vocabulary space
   - `temporal_softmax_loss`: Computes loss between predictions and ground truth

5. **Caption Sampling**:
   - During inference, captions are generated by repeatedly sampling the next word
   - The process starts with a START token and continues until an END token is generated

This component teaches fundamental concepts of sequence modeling and how to combine visual and textual information in a neural network architecture.

Sources: [assignments/2024/assignment3.md:45-47]()

## 2. Image Captioning with Transformers

The second component involves implementing Transformer models for image captioning. Transformers have largely replaced RNNs for many sequence modeling tasks due to their ability to capture long-range dependencies and support parallel training.

### Transformer Captioning Architecture

```mermaid
graph TD
    subgraph "Transformer Captioning Pipeline"
        Img["COCO Image"] --> CNNFeat["CNN Feature Extractor"]
        CNNFeat --> Features["image_features"]
        
        Features --> CaptioningTransformer["CaptioningTransformer class"]
        
        CaptioningTransformer --> WordEmbed["word_embedding layer"]
        WordEmbed --> PositionalEncoding["positional_encoding"]
        
        PositionalEncoding --> TransformerLayer["TransformerLayer class"]
        
        TransformerLayer --> MultiHead["MultiHeadAttention class"]
        MultiHead --> AddNorm1["add_and_norm1"]
        
        AddNorm1 --> PositionwiseFF["PositionwiseFeedForward class"]
        PositionwiseFF --> AddNorm2["add_and_norm2"]
        
        AddNorm2 --> OutputLayer["output_projection"]
        
        subgraph "Inference"
            CaptioningTransformer --> Sample["sample method"]
            Sample --> Output["Generated Caption"]
        end
    end
```

### Implementation Details

The Transformer-based image captioning implementation includes these key components:

1. **CaptioningTransformer Class**: The main class that implements the Transformer architecture for image captioning:
   - Manages the overall workflow of embedding, attention, and generation
   - Contains methods for both training and inference

2. **Transformer Layers**:
   - `TransformerLayer`: Implements a single layer of the Transformer architecture
   - Combines multi-head attention and position-wise feed-forward networks
   - Includes layer normalization and residual connections

3. **Attention Mechanism**:
   - `MultiHeadAttention`: Implements the multi-head attention mechanism
   - Allows the model to jointly attend to information from different representation subspaces
   - Applies dropout to attention weights for regularization

4. **Position-wise Feed-Forward Networks**:
   - `PositionwiseFeedForward`: Processes outputs from the attention mechanism
   - Consists of two linear transformations with a ReLU activation in between

5. **Positional Encoding**:
   - Adds information about word positions in the sequence
   - Uses sine and cosine functions of different frequencies

6. **Training and Inference**:
   - During training, teacher forcing is used (ground truth words as input)
   - During inference, previously generated words are fed back as input

This component demonstrates how modern Transformer architectures can be applied to complex sequence generation tasks.

Sources: [assignments/2024/assignment3.md:49-51](), [assignments/2022/assignment3.md:10]()

## 3. Generative Adversarial Networks

The third component introduces Generative Adversarial Networks (GANs), which are powerful generative models that can create new data samples resembling a training dataset.

### GAN Architecture

```mermaid
graph TD
    subgraph "GAN Architecture"
        Noise["Random Noise z"] --> Generator["Generator Network G"]
        Generator --> FakeImg["Fake Images G(z)"]
        
        RealImg["Real Images x"] --> Discriminator["Discriminator Network D"]
        FakeImg --> Discriminator
        
        Discriminator --> DReal["D(x): P(Real|Real)"]
        Discriminator --> DFake["D(G(z)): P(Real|Fake)"]
        
        DReal --> DLoss["Discriminator Loss"]
        DFake --> DLoss
        DLoss --> DOptim["Discriminator Optimizer"]
        
        DFake --> GLoss["Generator Loss"]
        GLoss --> GOptim["Generator Optimizer"]
    end
```

### Implementation Details

The GAN implementation consists of these key components:

1. **Generator Network**:
   - Takes random noise as input and generates fake images
   - Implemented as a series of transpose convolutional layers
   - Uses batch normalization and ReLU activations to stabilize training
   - Output layer uses Tanh activation to generate images in [-1, 1] range

2. **Discriminator Network**:
   - Takes images (real or fake) as input and predicts whether they are real
   - Implemented as a series of convolutional layers
   - Uses leaky ReLU activations to prevent dead neurons
   - Output is a single scalar judgment value

3. **Loss Functions**:
   - Least Squares GAN (LSGAN) loss is used instead of the original GAN loss
   - Discriminator loss: minimize (D(x) - 1)² + (D(G(z)))²
   - Generator loss: minimize (D(G(z)) - 1)²
   - These loss functions help stabilize training compared to the original GAN loss

4. **Training Process**:
   - Alternates between training the discriminator and the generator
   - Uses separate optimizers for each network
   - Employs strategies to balance the training of both networks

5. **Semi-Supervised Learning**:
   - Extends GANs to improve classifier performance with limited labeled data
   - Leverages the discriminator's ability to learn useful representations

This component demonstrates both the theory and practice of adversarial training for generative modeling.

Sources: [assignments/2024/assignment3.md:53-55]()

## 4. Self-Supervised Learning

The fourth component explores self-supervised learning, a technique that leverages unlabeled data to learn useful visual representations that can be fine-tuned for downstream tasks with limited labeled data.

### Self-Supervised Learning Architecture

```mermaid
graph TD
    subgraph "Self-Supervised Learning Pipeline"
        Unlabeled["Unlabeled Images"] --> Augment["Data Augmentation"]
        Augment --> View1["Augmented View 1"]
        Augment --> View2["Augmented View 2"]
        
        View1 --> Encoder["Encoder Network f(·)"]
        View2 --> Encoder
        
        Encoder --> Z1["Embedding z1"]
        Encoder --> Z2["Embedding z2"]
        
        Z1 --> SimCLR["SimCLR Contrastive Loss"]
        Z2 --> SimCLR
        
        SimCLR --> Pretrained["Pretrained Encoder"]
        
        Pretrained --> Freeze["Freeze Encoder"]
        Freeze --> Classifier["Classification Head"]
        
        LabeledData["Labeled Images"] --> Classifier
        Classifier --> Finetune["Fine-tuned Model"]
    end
```

### Implementation Details

The self-supervised learning implementation includes these key components:

1. **SimCLR Framework**:
   - Based on the "Simple Framework for Contrastive Learning of Visual Representations"
   - Learns representations by maximizing agreement between differently augmented views of the same data

2. **Data Augmentation**:
   - Creates multiple views of the same image using random transformations
   - Common augmentations include random crops, flips, color jitter, and grayscale conversion
   - Critical for creating diverse views while preserving semantic content

3. **Encoder Network**:
   - Typically a ResNet architecture that extracts features from images
   - Maps input images to a representation space (embedding)

4. **Contrastive Loss**:
   - NT-Xent (Normalized Temperature-scaled Cross Entropy) loss
   - Pulls positive pairs (augmentations of the same image) closer in embedding space
   - Pushes negative pairs (augmentations of different images) apart
   - Temperature parameter τ controls the concentration of the distribution

5. **Fine-tuning Process**:
   - After self-supervised pre-training, the encoder is fine-tuned on labeled data
   - Options include linear evaluation (freeze encoder) or full fine-tuning
   - Demonstrates how self-supervised learning can improve performance with limited labeled data

This component shows how to leverage large amounts of unlabeled data to learn useful visual representations, a powerful technique for real-world applications where labeled data is scarce.

Sources: [assignments/2024/assignment3.md:57-59]()

## Extra Credit: Image Captioning with LSTMs

The extra credit component extends the vanilla RNN implementation with Long Short-Term Memory (LSTM) units, which are better at capturing long-range dependencies in sequences.

### LSTM Captioning Architecture

```mermaid
graph TD
    subgraph "LSTM Captioning Pipeline"
        Img["COCO Image"] --> CNNFeat["CNN Feature Extractor"]
        CNNFeat --> Features["image_features"]
        Features --> CaptioningRNN["CaptioningRNN with LSTM mode"]
        
        CaptioningRNN --> WordEmbed["word_embedding layer"]
        
        WordEmbed --> LSTMCell["lstm_step_forward"]
        
        PrevH["prev_h"] --> LSTMCell
        PrevC["prev_c"] --> LSTMCell
        
        LSTMCell --> Gates["i, f, o, g gates"]
        Gates --> NextC["next_c (cell state)"]
        NextC --> NextH["next_h (hidden state)"]
        
        NextH --> Temporal["temporal_affine_forward"]
        Temporal --> Softmax["softmax_loss"]
        
        subgraph "Inference"
            CaptioningRNN --> Sample["sample method"]
            Sample --> Output["Generated Caption"]
        end
    end
```

### Implementation Details

The LSTM-based image captioning implementation includes these key components:

1. **LSTM Cell Architecture**:
   - Extends the RNN with gating mechanisms:
     - Forget gate (f): Controls what information to discard from cell state
     - Input gate (i): Controls what new information to store in cell state
     - Output gate (o): Controls what information to output from cell state
     - Cell update (g): Generates candidate values to add to cell state

2. **LSTM Step Forward/Backward**:
   - `lstm_step_forward`: Implements a single time step of an LSTM
   - `lstm_step_backward`: Computes gradients for backpropagation
   - Manages both hidden state and cell state updates

3. **Cell State Mechanism**:
   - The cell state acts as a conveyor belt running through the sequence
   - Allows information to flow unchanged, preventing the vanishing gradient problem
   - Enables learning of long-range dependencies

4. **Integration with CaptioningRNN**:
   - Reuses the same CaptioningRNN class with an LSTM mode
   - Handles the additional complexity of the cell state

This component demonstrates how LSTMs improve upon vanilla RNNs by addressing the vanishing gradient problem and enabling better modeling of long-term dependencies in sequential data.

Sources: [assignments/2024/assignment3.md:61-63]()

## Submission Requirements

After completing the notebooks, students must:

1. Run `collect_submission.ipynb` to generate:
   - `a3_code_submission.zip`: A zip file containing the Python code
   - `a3_inline_submission.pdf`: A PDF containing all notebooks with outputs

2. Submit both files to Gradescope for grading

Sources: [assignments/2024/assignment3.md:67-84]()

---

# Page: Tutorials

# Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/cvplot.png](assets/cvplot.png)
- [assignments/2019/assignment1.md](assignments/2019/assignment1.md)
- [assignments/2019/spring1819_assignment1.zip](assignments/2019/spring1819_assignment1.zip)
- [classification.md](classification.md)
- [python-numpy-tutorial.md](python-numpy-tutorial.md)
- [setup.md](setup.md)

</details>



This page provides an overview of the supplementary learning materials and setup instructions available in the CS231n (Deep Learning for Computer Vision) course. These tutorials are designed to help students acquire the necessary foundational skills and set up their development environments before diving into the course assignments.

## Overview

The CS231n tutorials consist of three main components:

1. Python and NumPy Tutorial - A comprehensive introduction to Python programming and scientific computing using NumPy
2. Environment Setup - Instructions for configuring either local or cloud-based development environments
3. Jupyter and Colab - Guide to using Jupyter notebooks and Google Colaboratory for assignments

These materials are especially helpful for students without prior experience in Python, scientific computing, or machine learning development environments.

```mermaid
graph TD
    Tutorials["Tutorials"] --> PythonNumpy["Python/NumPy Tutorial"]
    Tutorials --> Setup["Environment Setup"]
    Tutorials --> JupyterColab["Jupyter/Colab Tutorial"]
    
    PythonNumpy --> PythonBasics["Python Basics"]
    PythonNumpy --> NumPyArrays["NumPy Arrays"]
    PythonNumpy --> SciPyLib["SciPy Library"]
    PythonNumpy --> MatplotlibLib["Matplotlib"]
    
    Setup --> GoogleColab["Google Colaboratory"]
    Setup --> LocalSetup["Local Environment"]
    LocalSetup --> AnacondaEnv["Anaconda Virtual Env"]
    LocalSetup --> PythonVenv["Python venv"]
    
    JupyterColab --> JupyterNotebooks["Jupyter Notebooks"]
    JupyterColab --> ColabFeatures["Colab Features"]
    
    Tutorials -.-> Assignments["Course Assignments"]
```

Sources: 
- [python-numpy-tutorial.md:1-59]()
- [setup.md:1-16]()

## Python and NumPy Tutorial

The Python and NumPy tutorial provides a crash course on both the Python programming language and its use for scientific computing. This tutorial was originally contributed by Justin Johnson and is available as both a static document and an interactive Jupyter/Colab notebook.

### Content Overview

The tutorial covers the following topics:

| Section | Description |
|---------|-------------|
| Python Basics | Introduction to Python, basic data types, containers, functions, and classes |
| NumPy | Arrays, indexing, data types, array math, broadcasting, and documentation |
| SciPy | Image operations, MATLAB files, distance calculations |
| Matplotlib | Plotting, subplots, and image visualization |

### Accessing the Tutorial

The tutorial can be accessed in two ways:

1. **Google Colab (Recommended)** - Open directly in Google Colab by clicking the "Open in Colab" badge at the top of the tutorial page
2. **Jupyter Notebook** - Download the notebook and run it locally using Jupyter after setting up your environment

```mermaid
graph LR
    Start["Tutorial Start"] --> PythonIntro["Python Introduction"]
    PythonIntro --> DataTypes["Basic Data Types"]
    DataTypes --> Containers["Containers (Lists, Dicts, Sets, Tuples)"]
    Containers --> Functions["Functions"]
    Functions --> Classes["Classes"]
    Classes --> NumPyIntro["NumPy Introduction"]
    NumPyIntro --> Arrays["NumPy Arrays"]
    Arrays --> Indexing["Array Indexing"]
    Indexing --> DataTypes2["NumPy Data Types"]
    DataTypes2 --> ArrayMath["Array Math"]
    ArrayMath --> Broadcasting["Broadcasting"]
    Broadcasting --> SciPyIntro["SciPy Introduction"]
    SciPyIntro --> MatplotlibIntro["Matplotlib Introduction"]
```

Sources:
- [python-numpy-tutorial.md:12-58]()
- [python-numpy-tutorial.md:59-446]()
- [python-numpy-tutorial.md:447-905]()
- [python-numpy-tutorial.md:906-969]()

## Environment Setup

The course provides two options for setting up your development environment:

1. **Working remotely on Google Colaboratory (recommended)**
2. **Working locally on your machine**

### Google Colaboratory

Google Colaboratory (Colab) is a cloud-based Jupyter notebook environment that requires no setup and provides free access to hardware accelerators like GPUs and TPUs. It's the recommended option for this course.

**Setup Process:**
1. Connect Colab to your Google Drive
2. Upload the assignment folder to Drive
3. Open notebooks in Colab and work on them
4. Save your progress back to Drive

**Key Benefits:**
- No local setup required
- Pre-installed packages (PyTorch, TensorFlow, etc.)
- Free GPU/TPU access
- Easy sharing capabilities

### Local Environment

For those preferring to work locally, two options are provided:

#### Anaconda Virtual Environment (Recommended for Local Setup)

```
# Create a conda environment named cs231n with Python 3.7
conda create -n cs231n python=3.7

# Activate the environment
conda activate cs231n
```

#### Python venv

```
# Create a virtual environment named cs231n
python3.7 -m venv ~/cs231n

# Activate the environment
source ~/cs231n/bin/activate
```

#### Installing Required Packages

After setting up and activating either environment, install the required packages:

```
# Navigate to the assignment directory
cd assignment1

# Install dependencies
pip install -r requirements.txt
```

```mermaid
graph TD
    Start["Start Setup"] --> ChooseEnv["Choose Environment"]
    ChooseEnv --> Colab["Google Colaboratory"]
    ChooseEnv --> Local["Local Machine"]
    
    Colab --> ConnectDrive["Connect to Google Drive"]
    ConnectDrive --> UploadAssignment["Upload Assignment Folder"]
    UploadAssignment --> OpenNotebook["Open Notebook in Colab"]
    OpenNotebook --> EnableGPU["Enable GPU (optional)"]
    EnableGPU --> WorkOnAssignments["Work on Assignments"]
    
    Local --> ChooseVirtual["Choose Virtual Environment"]
    ChooseVirtual --> Anaconda["Anaconda"]
    ChooseVirtual --> Venv["Python venv"]
    
    Anaconda --> CreateCondaEnv["Create conda environment\n(conda create -n cs231n python=3.7)"]
    CreateCondaEnv --> ActivateCondaEnv["Activate environment\n(conda activate cs231n)"]
    ActivateCondaEnv --> InstallReqs["Install Requirements\n(pip install -r requirements.txt)"]
    
    Venv --> CreateVenv["Create Python venv\n(python3.7 -m venv ~/cs231n)"]
    CreateVenv --> ActivateVenv["Activate environment\n(source ~/cs231n/bin/activate)"]
    ActivateVenv --> InstallReqs
    
    InstallReqs --> StartJupyter["Start Jupyter Notebook"]
    StartJupyter --> WorkOnAssignments
```

Sources:
- [setup.md:7-42]()
- [setup.md:43-70]()
- [setup.md:71-94]()
- [setup.md:95-109]()

## Jupyter and Colab

This section covers the use of Jupyter notebooks and Google Colaboratory for working on assignments.

### Jupyter Notebooks

Jupyter notebooks are a web-based interactive computing platform that allows you to create and share documents containing:
- Live code
- Visualizations
- Explanatory text

They run locally in your web browser and are ideal for experimentation and rapid prototyping.

### Google Colaboratory

Colab is Google's version of Jupyter notebooks with enhanced features:

**Key Features:**
- Cloud-based (no local setup required)
- Pre-installed packages
- Free GPU/TPU access
- Integration with Google Drive
- Easy sharing capabilities

**Best Practices:**
- Save your work frequently as resources aren't guaranteed
- For GPU access: Select `Runtime -> Change runtime type -> Hardware Accelerator -> GPU`
- Maximum connection time is approximately 12 hours

### Relationship to Assignments

The tutorials and setup instructions prepare you for working on the course assignments. Each assignment is provided as a set of Jupyter notebooks and Python files that can be run either locally or in Colab.

```mermaid
graph TD
    subgraph "Development Environment"
        PythonNumpy["Python/NumPy\nKnowledge"]
        Env["Environment Setup\n(Colab or Local)"]
        JupyterColab["Jupyter/Colab\nProficiency"]
    end
    
    subgraph "Course Assignments"
        Assignment1["Assignment 1:\nImage Classification\n(kNN, SVM, Softmax, Neural Nets)"]
        Assignment2["Assignment 2:\nNeural Networks\n(CNN, BatchNorm, Dropout)"]
        Assignment3["Assignment 3:\nAdvanced Techniques\n(RNN, GANs, Style Transfer)"]
    end
    
    PythonNumpy --> Assignment1
    PythonNumpy --> Assignment2
    PythonNumpy --> Assignment3
    
    Env --> Assignment1
    Env --> Assignment2
    Env --> Assignment3
    
    JupyterColab --> Assignment1
    JupyterColab --> Assignment2
    JupyterColab --> Assignment3
```

Sources:
- [python-numpy-tutorial.md:60-87]()
- [setup.md:15-42]()
- [assignments/2019/assignment1.md:17-41]()

## Additional Resources

For more information on specific topics, refer to the following pages:

- For course content overview, see [Course Content](#2)
- For detailed assignment information, see [Assignments](#3)
- For Python and NumPy tutorial details, see [Python and NumPy Tutorial](#4.1)
- For environment setup details, see [Environment Setup](#4.2)
- For Jupyter and Colab details, see [Jupyter and Colab](#4.3)

Sources:
- [python-numpy-tutorial.md:13-15]()
- [python-numpy-tutorial.md:25-28]()
- [setup.md:37-41]()

---

# Page: Python and NumPy Tutorial

# Python and NumPy Tutorial

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [assets/badges/colab-open.svg](assets/badges/colab-open.svg)
- [assets/badges/colab.svg](assets/badges/colab.svg)
- [assets/cvplot.png](assets/cvplot.png)
- [classification.md](classification.md)
- [css/main.css](css/main.css)
- [python-colab.ipynb](python-colab.ipynb)
- [python-numpy-tutorial.md](python-numpy-tutorial.md)

</details>



This tutorial serves as an introduction to Python programming and NumPy for scientific computing, specifically tailored for CS231n (Deep Learning for Computer Vision). The material covered here provides the foundation needed to complete the course assignments and understand the implementation of computer vision algorithms. For environment setup instructions, see [Environment Setup](#4.2), and for information on using Jupyter notebooks and Google Colab, see [Jupyter and Colab](#4.3).

## Python and NumPy in CS231n Context

Python and NumPy form the foundation for implementing deep learning algorithms in this course. Understanding these tools is essential before diving into assignments.

```mermaid
graph TD
    CS231n["CS231n: Deep Learning for Computer Vision"] --> Prerequisites["Prerequisites"]
    CS231n --> Assignments["Assignments"]
    
    Prerequisites --> PythonNumPy["Python & NumPy Tutorial (You are here)"]
    Prerequisites --> Setup["Environment Setup"]
    Prerequisites --> Jupyter["Jupyter & Colab"]
    
    PythonNumPy --> PythonBasics["Python Basics: Data types, Containers, Functions, Classes"]
    PythonNumPy --> NumPyBasics["NumPy Fundamentals: Arrays, Indexing, Operations, Broadcasting"]
    PythonNumPy --> ExtraLibs["Additional Libraries: SciPy, Matplotlib"]
    
    PythonNumPy -.->|"Foundation for"| Assignments
```

Sources: [python-numpy-tutorial.md:15-28]()

## Python Fundamentals

Python is a high-level, dynamically typed programming language that's particularly well-suited for scientific computing and data analysis when combined with libraries like NumPy, SciPy, and Matplotlib.

### Python Versions

As of January 1, 2020, Python 2 is no longer supported. This course uses Python 3.7. Make sure you've correctly installed a Python 3 environment before proceeding.

Sources: [python-numpy-tutorial.md:113-118]()

### Basic Data Types

Python includes several fundamental data types that you'll use throughout your code:

```python
# Numbers (integers and floats)
x = 3           # Integer
y = 2.5         # Float

# Booleans
t = True
f = False

# Strings
hello = 'hello'
world = "world"
```

Sources: [python-numpy-tutorial.md:122-190]()

### Python Containers

Python provides several built-in container types for storing collections of data:

| Container | Description | Characteristics | Example |
|-----------|-------------|-----------------|---------|
| Lists | Ordered sequences | Mutable, mixed types | `[1, 2, 'text']` |
| Dictionaries | Key-value mappings | Fast lookups by key | `{'key': value}` |
| Sets | Unordered collections | Unique elements | `{1, 2, 3}` |
| Tuples | Ordered sequences | Immutable | `(1, 2, 3)` |

```mermaid
graph TD
    Python["Python Data Structures"] --> Lists["Lists [ordered, mutable]"]
    Python --> Dicts["Dictionaries {key:value}"]
    Python --> Sets["Sets {unique elements}"]
    Python --> Tuples["Tuples (immutable)"]
    
    Lists --> ListOps["Operations: append(), pop(), indexing, slicing"]
    Dicts --> DictOps["Operations: d[key], d.get(), d.items()"]
    Sets --> SetOps["Operations: add(), remove(), union, intersection"]
    Tuples --> TupleOps["Operations: indexing, unpacking"]
    
    Lists -.->|"Can convert to"| NumpyArrays["NumPy arrays (efficient, homogeneous)"]
```

#### Lists

Lists are similar to arrays in other languages but are more flexible:

```python
xs = [3, 1, 2]      # Create a list
xs[2] = 'foo'       # Lists can contain elements of different types
xs.append('bar')    # Add a new element
x = xs.pop()        # Remove and return the last element
```

List comprehensions provide a concise way to create and transform lists:

```python
nums = [0, 1, 2, 3, 4]
squares = [x ** 2 for x in nums]               # [0, 1, 4, 9, 16]
even_squares = [x ** 2 for x in nums if x % 2 == 0]  # [0, 4, 16]
```

Sources: [python-numpy-tutorial.md:200-280]()

#### Dictionaries

Dictionaries store key-value pairs:

```python
d = {'cat': 'cute', 'dog': 'furry'}
print(d['cat'])           # Prints: cute
d['fish'] = 'wet'         # Add a new entry
print(d.get('monkey', 'N/A'))  # Get with default: N/A
```

Dictionary comprehensions:

```python
nums = [0, 1, 2, 3, 4]
even_num_to_square = {x: x ** 2 for x in nums if x % 2 == 0}
# Result: {0: 0, 2: 4, 4: 16}
```

Sources: [python-numpy-tutorial.md:284-330]()

#### Sets and Tuples

Sets store unique elements, while tuples are immutable ordered collections:

```python
# Sets
animals = {'cat', 'dog'}
animals.add('fish')      # Add an element
animals.remove('cat')    # Remove an element

# Tuples
point = (5, 6)           # Create a tuple
d = {(x, x + 1): x for x in range(10)}  # Tuples can be dictionary keys
```

Sources: [python-numpy-tutorial.md:334-391]()

### Functions and Classes

Functions and classes are fundamental building blocks in Python:

```python
# Function definition
def sign(x):
    if x > 0:
        return 'positive'
    elif x < 0:
        return 'negative'
    else:
        return 'zero'

# Class definition
class Greeter(object):
    def __init__(self, name):      # Constructor
        self.name = name           # Instance variable
        
    def greet(self, loud=False):   # Instance method
        if loud:
            print('HELLO, %s!' % self.name.upper())
        else:
            print('Hello, %s' % self.name)
```

Sources: [python-numpy-tutorial.md:395-452]()

## NumPy

NumPy is the core library for scientific computing in Python, providing high-performance multidimensional arrays and functions to work with these arrays.

```mermaid
graph TD
    NumPy["NumPy Library"] --> Arrays["ndarray (n-dimensional array)"]
    Arrays --> Creation["Array Creation Methods"]
    Arrays --> Indexing["Array Indexing Methods"]
    Arrays --> Operations["Array Operations"]
    
    Creation --> FromLists["From Lists: np.array()"]
    Creation --> Zeros["Zeros: np.zeros()"]
    Creation --> Ones["Ones: np.ones()"]
    Creation --> Random["Random: np.random.random()"]
    Creation --> Eye["Identity: np.eye()"]
    
    Indexing --> BasicIdx["Basic Indexing: a[i,j]"]
    Indexing --> Slicing["Slicing: a[i:j,k:l]"]
    Indexing --> BoolIdx["Boolean Indexing: a[a>0]"]
    Indexing --> IntArrayIdx["Integer Array Indexing"]
    
    Operations --> Math["Element-wise Math"]
    Operations --> Dot["Matrix Operations: np.dot()"]
    Operations --> Broadcasting["Broadcasting"]
    Operations --> Aggregation["Aggregation: sum, mean, etc."]
```

Sources: [python-numpy-tutorial.md:456-461]()

### Arrays

NumPy arrays are the foundation of the library. They are similar to lists but are fixed in size and contain elements of the same type. This homogeneity allows NumPy to perform operations efficiently.

```python
import numpy as np

# Create a rank 1 array
a = np.array([1, 2, 3])   
print(a.shape)            # (3,)

# Create a rank 2 array
b = np.array([[1,2,3], [4,5,6]])
print(b.shape)            # (2, 3)
```

NumPy provides many functions to create arrays:

| Function | Description | Example |
|----------|-------------|---------|
| `np.zeros()` | Array of zeros | `np.zeros((2,2))` |
| `np.ones()` | Array of ones | `np.ones((1,2))` |
| `np.full()` | Array of constant value | `np.full((2,2), 7)` |
| `np.eye()` | Identity matrix | `np.eye(2)` |
| `np.random.random()` | Random values | `np.random.random((2,2))` |

Sources: [python-numpy-tutorial.md:465-513]()

### Array Indexing

NumPy offers several ways to index into arrays:

#### Slicing

Similar to Python lists, NumPy arrays can be sliced:

```python
a = np.array([[1,2,3,4], [5,6,7,8], [9,10,11,12]])

# Select the subarray consisting of the first 2 rows and columns 1 and 2
b = a[:2, 1:3]   # b is [[2 3], [6 7]]
```

A key difference from Python lists: a slice of an array is a view of the same data, not a copy. So modifying the slice will modify the original array.

Sources: [python-numpy-tutorial.md:520-545]()

#### Boolean Indexing

Boolean indexing lets you select elements based on conditions:

```python
a = np.array([[1,2], [3,4], [5,6]])
bool_idx = (a > 2)   # Find elements > 2
print(a[bool_idx])   # Prints [3 4 5 6]

# Shorter syntax
print(a[a > 2])      # Also prints [3 4 5 6]
```

Sources: [python-numpy-tutorial.md:634-660]()

### Array Math

NumPy provides element-wise operations that work directly on arrays:

```python
x = np.array([[1,2], [3,4]])
y = np.array([[5,6], [7,8]])

# Element-wise operations
print(x + y)        # Addition: [[6 8], [10 12]]
print(x - y)        # Subtraction: [[-4 -4], [-4 -4]]
print(x * y)        # Multiplication: [[5 12], [21 32]]
print(x / y)        # Division: [[0.2 0.33], [0.43 0.5]]
```

For matrix operations like dot product, use the `dot` function:

```python
v = np.array([9, 10])
w = np.array([11, 12])
print(v.dot(w))     # Inner product: 219

x = np.array([[1,2], [3,4]])
print(x.dot(v))     # Matrix/vector: [29 67]
print(x.dot(y))     # Matrix/matrix: [[19 22], [43 50]]
```

Sources: [python-numpy-tutorial.md:693-760]()

### Broadcasting

Broadcasting allows NumPy to work with arrays of different shapes during arithmetic operations:

```mermaid
graph TD
    subgraph "Broadcasting Visualization"
        A["Matrix (4,3)"] --> Operation["+"]
        B["Vector (3,)"] --> B_expanded["Expanded to (4,3)\nby copying rows"]
        B_expanded --> Operation
        Operation --> Result["Result (4,3)"]
    end
    
    subgraph "Broadcasting Rules"
        R1["1. Match dimensions from the right"]
        R2["2. Size 1 dimensions are stretched"]
        R3["3. Smaller arrays are 'broadcast' across larger ones"]
    end
```

Broadcasting example:

```python
# We will add a vector v to each row of a matrix x
x = np.array([[1,2,3], [4,5,6], [7,8,9], [10,11,12]])  # Shape (4,3)
v = np.array([1, 0, 1])  # Shape (3,)
y = x + v  # v is broadcast to shape (4,3)
```

Sources: [python-numpy-tutorial.md:802-895]()

## SciPy and Matplotlib

While NumPy provides the foundation for array computations, SciPy and Matplotlib extend this functionality for specific scientific computing and visualization needs.

### SciPy

SciPy builds on NumPy and provides additional functionality:

- **Image operations**: Read, write, and resize images
- **MATLAB file support**: Load and save MATLAB files
- **Distance calculations**: Compute distances between sets of points

```python
from scipy.misc import imread, imsave, imresize

# Read an image into a numpy array
img = imread('assets/cat.jpg')  # Shape (400, 248, 3)

# Resize the image
img_resized = imresize(img, (300, 300))

# Save the image
imsave('assets/cat_resized.jpg', img_resized)
```

Sources: [python-numpy-tutorial.md:957-1006]()

### Matplotlib

Matplotlib is used for creating visualizations:

```python
import matplotlib.pyplot as plt

# Plotting
x = np.arange(0, 10, 0.1)
y = np.sin(x)
plt.plot(x, y)
plt.show()

# Display an image
img = plt.imread('assets/cat.jpg')
plt.imshow(img)
plt.show()
```

## NumPy in Computer Vision Applications

In CS231n, you'll use NumPy for various computer vision tasks:

```mermaid
graph TD
    Numpy["NumPy in CV/Deep Learning"] --> ImageRep["Image Representation\nHeight × Width × Channels"]
    Numpy --> ImgProc["Image Processing\nFiltering, Normalization"]
    Numpy --> Models["Model Implementation"]
    
    ImageRep --> ArrayOps["Array Operations"]
    ImgProc --> ArrayOps
    Models --> ArrayOps
    
    Models --> Layers["Neural Network Layers"]
    Layers --> FC["Fully Connected\nnp.dot(X,W) + b"]
    Layers --> Conv["Convolution\nnp.correlate"]
    Layers --> Pooling["Pooling\nnp.max over regions"]
    
    Models --> Activation["Activation Functions"]
    Activation --> ReLU["ReLU\nnp.maximum(0,X)"]
    Activation --> Softmax["Softmax\nnp.exp(x)/sum(np.exp(x))"]
    
    Models --> Loss["Loss Functions"]
    Loss --> SVM["SVM Loss"]
    Loss --> CrossEntropy["Cross-Entropy Loss"]
```

Here are some common NumPy operations you'll use in assignments:

| Operation | NumPy Implementation | CV/DL Application |
|-----------|----------------------|-------------------|
| Matrix multiplication | `np.dot(X, W)` | Fully connected layers |
| Element-wise maximum | `np.maximum(0, X)` | ReLU activation |
| Sum over axis | `np.sum(X, axis=0)` | Loss computation |
| Normalization | `(X - mean) / std` | Image preprocessing |
| Argmax | `np.argmax(X, axis=1)` | Class prediction |

Sources: [python-numpy-tutorial.md:733-776](), [classification.md:11-15]()

## Conclusion

This tutorial has covered the essential Python and NumPy concepts needed for the CS231n course. Python provides the programming foundation, while NumPy enables efficient numerical computations necessary for implementing computer vision and deep learning algorithms.

As you move forward with the course assignments, you'll build on these basics to implement increasingly complex models for image classification and other computer vision tasks.

For interactive practice, you can follow along with the provided Jupyter and Colab notebooks. See [Jupyter and Colab](#4.3) for more details on using these environments.

Sources: [python-numpy-tutorial.md:7-11](), [python-numpy-tutorial.md:60-87]()

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/cloud-check-https.png](assets/cloud-check-https.png)
- [assets/cloud-config-image.png](assets/cloud-config-image.png)
- [assets/cloud-create-image.png](assets/cloud-create-image.png)
- [assets/cloud-create-instance.png](assets/cloud-create-instance.png)
- [assets/cloud-dashboard-screen.png](assets/cloud-dashboard-screen.png)
- [assets/cloud-instance-started.png](assets/cloud-instance-started.png)
- [assets/cloud-jupyter-console.png](assets/cloud-jupyter-console.png)
- [assets/cloud-jupyter-screen.png](assets/cloud-jupyter-screen.png)
- [assets/cloud-launching-screen.png](assets/cloud-launching-screen.png)
- [assets/terminal-coursework.jpg](assets/terminal-coursework.jpg)
- [assets/terminal-development.jpg](assets/terminal-development.jpg)
- [assets/terminal-my.jpg](assets/terminal-my.jpg)
- [assets/terminal-shared.jpg](assets/terminal-shared.jpg)
- [assignments/2019/assignment1.md](assignments/2019/assignment1.md)
- [assignments/2019/spring1819_assignment1.zip](assignments/2019/spring1819_assignment1.zip)
- [setup.md](setup.md)
- [terminal-tutorial.md](terminal-tutorial.md)

</details>



This page provides instructions for setting up development environments for CS231n assignments. You'll learn how to configure both cloud-based and local development environments to complete coursework effectively. This guide covers Google Colaboratory (the recommended option) as well as local setup using virtual environments.

For information on using Jupyter notebooks and Google Colab features, see [Jupyter and Colab](#4.3).

Sources: [setup.md:7-14]()

## Overview of Setup Options

The CS231n course provides two main options for your development environment:

**Title: CS231n Environment Setup Options**
```mermaid
graph TD
    Start["CS231n Environment Setup"] --> Choose["Choose Setup Option"]
    Choose --> Remote["Remote: Google Colaboratory (Recommended)"]
    Choose --> Local["Local: Virtual Environment"]
    Local --> Anaconda["Anaconda Virtual Environment (Recommended for local)"]
    Local --> Venv["Python venv"]
    Remote --> ColabSetup["Connect Colab to Google Drive"]
    Anaconda --> AnacondaSetup["Create & Activate conda env"]
    Venv --> VenvSetup["Create & Activate venv"]
    AnacondaSetup --> PackageInstall["Install Required Packages"]
    VenvSetup --> PackageInstall
    ColabSetup --> UploadAssignment["Upload Assignment to Drive"]
    PackageInstall --> DownloadData["Download Datasets"]
    UploadAssignment --> UseColab["Work in Colab Notebooks"]
    DownloadData --> UseJupyter["Work in Jupyter Notebooks"]
    UseColab --> SaveToDrive["Save Progress to Drive"]
    UseJupyter --> SaveLocally["Save Progress Locally"]
```

Sources: [setup.md:7-14]()

## Working Remotely on Google Colaboratory

Google Colaboratory (Colab) is the recommended way to work on assignments. It combines Jupyter notebook functionality with Google Drive integration, runs entirely in the cloud, and comes preinstalled with many packages (e.g., PyTorch and TensorFlow). A key benefit is free access to hardware accelerators like GPUs and TPUs, which will be particularly useful for assignments 2 and 3.

### Requirements

To use Colab, you must have:
- A Google account
- An associated Google Drive

### Setting Up Google Colab

1. Connect Colab to your Google Drive:
   - Click the wheel in the top right corner and select `Settings`
   - Click on the `Manage Apps` tab
   - Select `Connect more apps` which brings up a `GSuite Marketplace` window
   - Search for **Colab** then click `Add`

### Workflow

**Title: Google Colab Workflow for CS231n Assignments**
```mermaid
sequenceDiagram
    participant Student
    participant Colab as "Google Colab"
    participant Drive as "Google Drive"
    participant Notebook as "assignment1/knn.ipynb"
    participant DataLoader as "cs231n/data_utils.py"
    
    Student->>Drive: Connect Colab to Drive
    Student->>Drive: Upload assignment1.zip
    Student->>Colab: Open knn.ipynb from Drive
    Student->>Colab: Set runtime_type=GPU
    Student->>Notebook: Execute get_CIFAR10_data()
    DataLoader->>Notebook: Load CIFAR10 data
    Student->>Notebook: Implement compute_distances_two_loops()
    Student->>Notebook: Implement predict_labels()
    Student->>Notebook: Test with cross_validation()
    Colab->>Drive: Save progress
    Student->>Drive: Download completed notebook
    Student->>Student: Run collectSubmission.sh
```

The recommended workflow:
1. Download the assignment zip file provided for each assignment
2. Upload the folder to Drive
3. Open the notebooks in Colab and work on them
4. Save your progress back to Drive

### Best Practices

There are important limitations to be aware of when working with Colab:

- **Resource limitations**: If you are idle for a certain amount of time or your total connection time exceeds the maximum allowed time (~12 hours), the Colab VM will disconnect.
- **Data persistence**: Any unsaved progress will be lost when disconnected.

**Therefore, get into the habit of frequently saving your code whilst working on assignments.**

### Using a GPU

To use a GPU in Colab:
1. Click `Runtime -> Change runtime type -> Hardware Accelerator -> GPU`
2. Your Colab instance will automatically be backed by GPU compute

### Additional Resources

For more information about Google Colab:
- [Intro to Google Colab](https://www.youtube.com/watch?v=inN8seMm7UI)
- [Welcome to Colab](https://colab.research.google.com/notebooks/intro.ipynb)
- [Overview of Colab Features](https://colab.research.google.com/notebooks/basic_features_overview.ipynb)

Sources: [setup.md:15-42]()

## Working Locally on Your Machine

If you wish to work locally (especially if you have GPU-backed hardware), you should use a virtual environment. Ensure you are using Python 3.7 as **Python 2 is no longer supported**.

**Title: Local Environment Setup for CS231n**
```mermaid
graph TD
    Student["Student"] --> CreateEnv["Create Virtual Environment"]
    CreateEnv --> CondaEnv["conda create -n cs231n python=3.7"]
    CreateEnv --> VenvEnv["python3.7 -m venv ~/cs231n"]
    CondaEnv --> ActivateConda["conda activate cs231n"]
    VenvEnv --> ActivateVenv["source ~/cs231n/bin/activate"]
    ActivateConda --> InstallReq["pip install -r requirements.txt"]
    ActivateVenv --> InstallReq
    InstallReq --> GetData["./cs231n/datasets/get_datasets.sh"]
    GetData --> StartJupyter["jupyter notebook"]
    StartJupyter --> OpenAssignment["Open assignment1/knn.ipynb"]
    OpenAssignment --> ImplementKNN["Implement k_nearest_neighbor.py functions"]
    ImplementKNN --> ImplementSVM["Implement linear_svm.py functions"]
    ImplementSVM --> TestCode["Run test cells"]
    TestCode --> Submit["Run collectSubmission.sh"]
```

Sources: [setup.md:44-45](), [assignment1.md:25-70]()

### Anaconda Virtual Environment (Recommended)

Anaconda is strongly recommended because it provides an easy way to handle package dependencies and comes with MKL optimizations by default, which gives your `numpy` and `scipy` code significant speed-ups without requiring any code changes.

#### Setting Up Anaconda

1. Download and install the free [Anaconda Python distribution](https://www.anaconda.com/download/) (Python 3 version, which currently installs Python 3.7)
2. Create a virtual environment for CS231n:
   ```bash
   conda create -n cs231n python=3.7
   ```
3. Activate the environment:
   ```bash
   conda activate cs231n
   ```
4. Verify the environment is active by checking the Python path:
   ```bash
   which python
   # Should show a path like '/Users/username/anaconda3/envs/cs231n/bin/python'
   ```

To deactivate the environment, either run `conda deactivate cs231n` or exit the terminal.

For more detailed instructions on managing virtual environments with Anaconda, refer to [this page](https://docs.conda.io/projects/conda/en/latest/user-guide/tasks/manage-environments.html).

Sources: [setup.md:46-70]()

### Python venv

As of Python 3.3, Python natively ships with a lightweight virtual environment module called [venv](https://docs.python.org/3/library/venv.html). Each virtual environment packages its own independent set of installed Python packages that are isolated from system-wide Python packages.

#### Setting Up venv

1. Create a virtual environment for CS231n:
   ```bash
   python3.7 -m venv ~/cs231n
   ```
2. Activate the environment:
   ```bash
   source ~/cs231n/bin/activate
   ```
3. Verify the environment is active by checking the Python path:
   ```bash
   which python
   # Should show a path like '/Users/username/cs231n/bin/python'
   ```

To deactivate the environment, either run `deactivate` or exit the terminal.

Sources: [setup.md:72-94]()

### Installing Packages

Once you've **setup** and **activated** your virtual environment (via `conda` or `venv`), install the libraries needed to run the assignments using `pip`:

1. Navigate to the assignment directory:
   ```bash
   cd assignment1  # cd to the assignment directory
   ```
2. Install dependencies:
   ```bash
   # install assignment dependencies
   # since the virtual env is activated,
   # this pip is associated with the
   # python binary of the environment
   pip install -r requirements.txt
   ```

Sources: [setup.md:96-108]()

## Working on Assignments

### Downloading Datasets

For assignments requiring datasets (like CIFAR-10 for Assignment 1), you'll need to download them separately after obtaining the starter code:

```bash
cd cs231n/datasets
./get_datasets.sh
```

### Starting Jupyter Notebook

After setting up your environment and installing dependencies, start the IPython notebook server from the assignment directory:

```bash
jupyter notebook
```

This will open a browser window where you can navigate to the assignment notebooks.

Sources: [assignment1.md:25-39]()

## Legacy Option: Terminal.com

*Note: This section is included for historical reference. Terminal.com may no longer be supported for this course.*

In previous course offerings, Terminal.com was provided as an option for developing and testing implementations. If this option is still available:

1. Sign up for an account on [Terminal.com](https://www.stanfordterminalcloud.com)
2. For each assignment, use the provided shared terminal snapshot link
3. Click the "Start" button to clone the shared snapshot to your account
4. Find the terminal under the "My Terminals" tab
5. Work on the assignments in the terminal environment which has Jupyter Notebook and other dependencies pre-configured

Sources: [terminal-tutorial.md:6-38]()

## Troubleshooting

### Common Issues with Matplotlib on macOS

If you're working in a virtual environment on macOS, you may encounter errors with matplotlib due to the [issues described here](http://matplotlib.org/faq/virtualenv_faq.html). In this case, you may need to use the `start_ipython_osx.sh` script from the assignment directory instead of `jupyter notebook`.

Note that you may have to modify some variables within the script to match your version of Python/installation directory. The script assumes that your virtual environment is named `.env`.

### Package Version Conflicts

If you encounter version conflicts, try creating a fresh virtual environment and installing packages again.

Sources: [assignment1.md:46-49]()

---

# Page: Jupyter and Colab

# Jupyter and Colab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/ipython-tutorial/file-browser.png](assets/ipython-tutorial/file-browser.png)
- [assets/ipython-tutorial/notebook-1.png](assets/ipython-tutorial/notebook-1.png)
- [assets/ipython-tutorial/notebook-2.png](assets/ipython-tutorial/notebook-2.png)
- [assets/ipython-tutorial/notebook-3.png](assets/ipython-tutorial/notebook-3.png)
- [assets/ipython-tutorial/notebook-error.png](assets/ipython-tutorial/notebook-error.png)
- [assets/ipython-tutorial/save-notebook.png](assets/ipython-tutorial/save-notebook.png)
- [jupyter-colab-tutorial.md](jupyter-colab-tutorial.md)
- [jupyter-notebook-tutorial.ipynb](jupyter-notebook-tutorial.ipynb)

</details>



This document explains how to use Jupyter notebooks and Google Colab for CS231n course assignments. These tools provide interactive computing environments essential for completing the programming exercises in this course.

## What are Jupyter Notebooks and Colab?

Jupyter notebooks are web-based interactive computing environments that allow you to create and share documents containing live code, visualizations, and narrative text. Google Colab is Google's implementation of Jupyter notebooks that runs entirely in the cloud.

```mermaid
flowchart LR
    subgraph "Local Environment"
        JupyterLocal["Jupyter Notebook"] --> LocalBrowser["Web Browser"]
        LocalCode["Python Code"] --> JupyterLocal
    end
    
    subgraph "Cloud Environment"
        Colab["Google Colab"] --> CloudBrowser["Web Browser"] 
        CloudCode["Python Code"] --> Colab
        Colab --> GoogleServers["Google's Servers"]
        GoogleServers --> GPUs["Free GPUs/TPUs"]
    end
    
    LocalBrowser --> User["CS231n Student"]
    CloudBrowser --> User
```

Sources: [jupyter-colab-tutorial.md:7-17]()

### Jupyter Notebooks

Jupyter notebooks let you write and execute Python code locally in your web browser. They make it easy to experiment with code in small chunks, making them ideal for scientific computing and the CS231n assignments.

Key features:
- Interactive code execution
- Rich output display (text, images, plots)
- Mix of code and documentation in a single document
- Cell-by-cell execution for incremental development

### Google Colab

Colab extends the Jupyter notebook concept with several advantages:

- **Cloud-based**: No local setup required
- **Pre-installed packages**: Many data science and ML libraries come pre-installed
- **Free hardware acceleration**: Limited access to GPUs and TPUs
- **Easy sharing**: Notebooks can be easily shared with others
- **Persistent storage**: Integration with Google Drive

Sources: [jupyter-colab-tutorial.md:7-17]()

## Getting Started with Notebooks

You can use either Jupyter notebooks locally or Google Colab in the cloud for CS231n assignments.

```mermaid
flowchart TD
    Start["Start"] --> Decision{"Choose Environment"}
    
    Decision -->|"Cloud-based"| Colab["Google Colab"]
    Decision -->|"Local"| Jupyter["Jupyter Notebook"]
    
    Colab --> OpenColab["Click 'Open in Colab' Badge"]
    Jupyter --> InstallJupyter["Install Jupyter: pip install notebook"]
    
    InstallJupyter --> DownloadNB["Download Notebook File"]
    DownloadNB --> RunJupyter["Run: jupyter notebook"]
    RunJupyter --> OpenBrowser["Open http://localhost:8888"]
    
    OpenColab --> WorkColab["Work in Colab Environment"]
    OpenBrowser --> WorkJupyter["Work in Jupyter Environment"]
    
    WorkColab --> Complete["Complete Assignment"]
    WorkJupyter --> Complete
```

Sources: [jupyter-colab-tutorial.md:19-27](), [jupyter-colab-tutorial.md:28-44]()

### Using Google Colab

To use Google Colab:

1. Click the "Open in Colab" badge on the assignment page
2. The notebook will open in Google Colab in your browser
3. You can run cells, modify code, and save your work to Google Drive

Google Colab is often the simplest option for most students, as it requires no setup and provides free access to GPUs.

Sources: [jupyter-colab-tutorial.md:19-27]()

### Setting Up Jupyter Locally

To run Jupyter notebooks locally:

1. Ensure your virtual environment is set up according to the course setup instructions
2. Install Jupyter: `pip install notebook`
3. Download the notebook file from the course website
4. Navigate to the directory containing the notebook
5. Run `jupyter notebook` in your terminal
6. Access the notebook server at http://localhost:8888 in your web browser

After launching, you'll see a file browser showing available notebooks:

Sources: [jupyter-colab-tutorial.md:28-44](), [assets/ipython-tutorial/file-browser.png]()

## Working with Notebook Cells

Notebooks are composed of cells, which can contain code or text (markdown). Understanding how to work with these cells is essential for completing the assignments.

```mermaid
flowchart TD
    Notebook["Notebook"] --> Cells["Cells"]
    
    Cells --> CodeCells["Code Cells"]
    Cells --> MarkdownCells["Markdown Cells"]
    
    CodeCells --> ExecuteCode["Execute Code: Shift+Enter"]
    ExecuteCode --> Output["Output Display"]
    
    subgraph "Cell Operations"
        Select["Select Cell: Click"] --> Edit["Edit: Enter"]
        Edit --> Run["Run: Shift+Enter"]
        Run --> NextCell["Move to Next Cell"]
        Select --> EscapeMode["Command Mode: Esc"]
        EscapeMode --> AddBelow["Add Below: b"]
        EscapeMode --> AddAbove["Add Above: a"]
        EscapeMode --> Delete["Delete: dd"]
    end
```

### Cell Execution and Workflow

To execute a cell:
1. Click on the cell (it will be highlighted)
2. Press `Shift+Enter` to run the cell
3. The output appears below the cell
4. After execution, the focus moves to the next cell

Global variables are shared between cells, allowing you to build on previous computations.

### Keyboard Shortcuts

Useful keyboard shortcuts for notebook efficiency:
- `Esc`: Exit edit mode (cell turns blue)
- `Enter`: Enter edit mode (cell turns green)
- `b`: Add cell below (when in command mode)
- `a`: Add cell above (when in command mode)
- `dd`: Delete selected cell (when in command mode)
- `Shift+Enter`: Run cell and move to next
- `Ctrl+Enter`: Run cell and stay on current

Sources: [jupyter-colab-tutorial.md:7-17](), [assets/ipython-tutorial/notebook-1.png](), [assets/ipython-tutorial/notebook-2.png](), [assets/ipython-tutorial/notebook-3.png]()

## Best Practices for CS231n Assignments

When working on CS231n assignments, follow these guidelines for the best experience:

```mermaid
flowchart TD
    Start["Start Assignment"] --> ReadInstructions["Read All Instructions First"]
    ReadInstructions --> ExecuteOrder["Execute Cells in Order: Top-to-Bottom"]
    ExecuteOrder --> ImplementCode["Implement Your Code in Designated Areas"]
    ImplementCode --> Test["Test Your Implementation"]
    Test --> Debug["Debug if Necessary"]
    Test -->|"Passes Tests"| SaveWork["Save Your Work"]
    Debug --> ImplementCode
    SaveWork --> Submit["Submit Assignment"]
    
    subgraph "Common Issues"
        OutOfOrder["Executing Cells Out of Order"] --> VariableErrors["Variable Not Defined Errors"]
        RestartKernel["Restart Kernel"] --> RerunAll["Re-run All Cells from Top"]
        UnsavedWork["Unsaved Work"] --> LostProgress["Lost Progress"]
    end
```

### Important Practices

1. **Execute in order**: Notebooks are designed to be run from top to bottom. Running cells out of order may cause errors.

2. **Kernel state**: The notebook's state persists as you execute cells. If you encounter unexpected behavior, try restarting the kernel (`Kernel -> Restart & Clear Output`) and running from the beginning.

3. **Save frequently**: Make sure to save your work regularly, especially after completing significant portions of the assignment.

4. **Watch for errors**: If you get a `NameError` or similar, it often means you've skipped a cell or run cells out of order.

5. **GPU considerations**: When using Colab, be aware of GPU session timeouts and save your work periodically.

Sources: [jupyter-colab-tutorial.md:7-17](), [assets/ipython-tutorial/notebook-error.png]()

## Troubleshooting

### Common Issues in Jupyter Notebooks

- **Variable not defined**: Ensure you've run all preceding cells that define the variable
- **Kernel crashing**: Your code may be using excessive memory; try simplifying or restarting the kernel
- **Package not found**: Install missing packages with `!pip install package_name` in a code cell

### Common Issues in Google Colab

- **Session timeout**: Colab sessions disconnect after periods of inactivity; save frequently
- **GPU unavailability**: Free GPU resources are limited and may not always be available
- **Runtime disconnections**: Long-running computations may cause disconnections; consider checkpointing

## Integrating with CS231n Assignments

The CS231n assignments are structured as Jupyter notebooks with specific cells where you'll implement your code.

```mermaid
flowchart TD
    subgraph "CS231n Assignment Structure"
        Notebook["Jupyter/Colab Notebook"] --> Instructions["Instructions & Background"]
        Instructions --> CodeCells["Code Cells with TODOs"]
        CodeCells --> TestCells["Test Cells"]
        TestCells --> Visualization["Results & Visualizations"]
    end
    
    subgraph "Workflow"
        Read["Read Instructions"] --> Implement["Implement Code in TODO Sections"]
        Implement --> RunTests["Run Test Cells"]
        RunTests -->|"Tests Pass"| ViewResults["View & Analyze Results"]
        RunTests -->|"Tests Fail"| Debug["Debug Implementation"]
        Debug --> Implement
    end
```

### Assignment Workflow

1. Read the instructions and background information
2. Look for cells containing `TODO` comments - these are where you need to add your code
3. Implement the required functionality
4. Run the test cells to verify your implementation
5. Fix any issues if the tests fail
6. Analyze the results and answer any questions in the notebook

Sources: [jupyter-colab-tutorial.md:7-17]()

## Conclusion

Jupyter notebooks and Google Colab are powerful tools for interactive computing and essential components of the CS231n course. Whether you choose to work locally with Jupyter or in the cloud with Colab, understanding how to effectively use these environments will help you successfully complete the course assignments.

Remember to:
- Save your work frequently
- Execute cells in order
- Read all instructions before implementing code
- Use keyboard shortcuts to improve efficiency

By following these guidelines, you'll be able to focus on learning the course material rather than wrestling with the tools.