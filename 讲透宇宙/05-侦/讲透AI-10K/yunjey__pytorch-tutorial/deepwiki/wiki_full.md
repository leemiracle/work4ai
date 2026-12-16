# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of the PyTorch Tutorials repository, a comprehensive collection of practical examples designed to help deep learning researchers and practitioners learn PyTorch. The repository offers concise, focused tutorials that demonstrate how to implement various neural network architectures and deep learning techniques using PyTorch. Most models in this repository are implemented in fewer than 30 lines of code, making them accessible and easy to understand.

For detailed information about specific components of the repository, see [Repository Structure](#1.1) and [Learning Path](#1.2).

Sources: [README.md:5-5]()

## Repository Organization

The PyTorch Tutorials repository is organized into a hierarchical structure with tutorials arranged by complexity level, from basic to advanced concepts. This organization provides a natural progression for learning PyTorch and deep learning concepts.

```mermaid
graph TD
    A["PyTorch Tutorials"] --> B["01-Basics"]
    A --> C["02-Intermediate"]
    A --> D["03-Advanced"]
    A --> E["04-Utils"]
    
    B --> B1["PyTorch Basics"]
    B --> B2["Linear Regression"]
    B --> B3["Logistic Regression"]
    B --> B4["Feedforward Neural Network"]
    
    C --> C1["Convolutional Neural Network"]
    C --> C2["Deep Residual Network"]
    C --> C3["Recurrent Neural Network"]
    C --> C4["Bidirectional RNN"]
    C --> C5["Language Model RNN-LM"]
    
    D --> D1["Generative Adversarial Networks"]
    D --> D2["Variational Auto-Encoder"]
    D --> D3["Neural Style Transfer"]
    D --> D4["Image Captioning CNN-RNN"]
    
    E --> E1["TensorBoard in PyTorch"]
```

Sources: [README.md:10-32]()

The repository contains four main categories of tutorials:

1. **Basics**: Fundamental PyTorch operations, simple models like linear and logistic regression, and feedforward neural networks.
2. **Intermediate**: More complex architectures including CNNs, RNNs, and their variations.
3. **Advanced**: Sophisticated models such as GANs, VAEs, and combined architectures like image captioning systems.
4. **Utilities**: Supporting tools for model development and visualization.

## Recommended Learning Path

The repository is designed to provide a structured learning experience. The following diagram illustrates the recommended progression through the tutorials:

```mermaid
flowchart LR
    start["Start"] --> basics["PyTorch Basics"]
    
    subgraph "Basic Models"
        basics --> linear["Linear Regression"]
        linear --> logistic["Logistic Regression"]
        logistic --> ffnn["Feedforward Neural Network"]
    end
    
    subgraph "Intermediate Models"
        ffnn --> cnn["Convolutional Neural Network"]
        ffnn --> rnn["Recurrent Neural Network"]
        rnn --> brnn["Bidirectional RNN"]
        rnn --> lm["Language Model RNN-LM"]
        cnn --> resnet["Deep Residual Network"]
    end
    
    subgraph "Advanced Models"
        cnn --> nst["Neural Style Transfer"]
        cnn & rnn --> ic["Image Captioning CNN-RNN"]
        intermediate["Intermediate Knowledge"] --> gan["Generative Adversarial Networks"]
        intermediate --> vae["Variational Auto-Encoder"]
    end
    
    "Basic Models" --> intermediate["Intermediate Knowledge"]
    "Intermediate Models" --> advanced["Advanced Knowledge"]
    
    tensorboard["TensorBoard Utils"] -.-> "Basic Models"
    tensorboard -.-> "Intermediate Models"
    tensorboard -.-> "Advanced Models"
```

Sources: [README.md:12-32]()

## Core Concepts and Technical Implementation

The repository demonstrates several key PyTorch concepts through practical implementations:

### Typical PyTorch Workflow

```mermaid
flowchart TD
    A["Create Tensors with requires_grad=True"] --> B["Build Computational Graph"]
    B --> C["Forward Pass"]
    C --> D["Compute Loss"]
    D --> E["Call loss.backward()"]
    E --> F["Access Gradients via tensor.grad"]
    F --> G["Update Parameters"]
    G -->|"Using Optimizer"| H["optimizer.step()"]
    G -->|"Manual Update"| I["tensor -= learning_rate * tensor.grad"]
    H --> J["Zero Gradients via optimizer.zero_grad()"]
    I --> J
    J -->|"Next Iteration"| C
```

### Model Architectures Relationship

```mermaid
graph TD
    FNN["Feedforward Neural Network"] --> CNN["Convolutional Neural Network"]
    FNN --> RNN["Recurrent Neural Network"]
    CNN --> ResNet["Deep Residual Network"]
    CNN --> NST["Neural Style Transfer"]
    RNN --> BRNN["Bidirectional RNN"]
    RNN --> RNNLM["Language Model RNN-LM"]
    
    CNN --> IC["Image Captioning CNN-RNN"]
    RNN --> IC
    
    FNN --> GAN["Generative Adversarial Networks"]
    FNN --> VAE["Variational Auto-Encoder"]
```

Sources: [README.md:12-29]()

## Getting Started

To use this repository, follow these steps:

```bash
git clone https://github.com/yunjey/pytorch-tutorial.git
cd pytorch-tutorial/tutorials/PATH_TO_PROJECT
python main.py
```

Sources: [README.md:38-42]()

### System Requirements

The tutorials require:

| Requirement | Version |
|-------------|---------|
| Python      | 2.7 or 3.5+ |
| PyTorch     | 0.4.0+  |

Sources: [README.md:46-48]()

It is recommended to complete the [Official PyTorch Tutorial](http://pytorch.org/tutorials/beginner/deep_learning_60min_blitz.html) before starting these tutorials.

## Repository Components

The following table summarizes the main components of the repository:

| Category | Component | Description |
|----------|-----------|-------------|
| Basics | PyTorch Basics | Fundamental tensor operations and automatic differentiation |
| Basics | Linear/Logistic Regression | Simple machine learning models |
| Basics | Feedforward Neural Network | Multi-layer perceptron for classification |
| Intermediate | CNN | Image classification models |
| Intermediate | RNN & variations | Sequence processing models |
| Intermediate | ResNet | Deep residual networks for image classification |
| Advanced | GAN | Generative models for creating new data |
| Advanced | VAE | Probabilistic generative models |
| Advanced | Neural Style Transfer | Artistic style transfer between images |
| Advanced | Image Captioning | Combined CNN-RNN system for image description |
| Utilities | TensorBoard | Visualization tools for model training |

Sources: [README.md:12-32]()

## License Information

The PyTorch Tutorials repository is released under the MIT License, allowing for free use, modification, and distribution of the code.

Sources: [LICENSE:1-21]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a technical overview of the PyTorch Tutorials repository structure, explaining how files and directories are organized and the relationships between different components. The repository contains a comprehensive collection of tutorial code examples organized by complexity level, designed to teach deep learning concepts using PyTorch. For information about the recommended progression through these tutorials, see [Learning Path](#1.2).

## Repository Organization

The PyTorch Tutorials repository follows a hierarchical organization with tutorials categorized by complexity level. Each tutorial is self-contained within its own directory.

```mermaid
graph TD
    root["pytorch-tutorial/"]
    tutorials["tutorials/"]
    logo["logo/"]
    readme["README.md"]
    license["LICENSE"]
    gitignore[".gitignore"]
    
    root --> tutorials
    root --> logo
    root --> readme
    root --> license
    root --> gitignore
    
    tutorials --> basics["01-basics/"]
    tutorials --> intermediate["02-intermediate/"]
    tutorials --> advanced["03-advanced/"]
    tutorials --> utils["04-utils/"]
```

Sources: [README.md:1-53](), [LICENSE:1-22](), [.gitignore:1-6]()

## Top-Level Files and Directories

The repository contains the following top-level files and directories:

| Component | Type | Description |
|-----------|------|-------------|
| `README.md` | File | Contains repository overview, tutorial links, and setup instructions |
| `LICENSE` | File | MIT License agreement for the repository |
| `.gitignore` | File | Specifies files to exclude from version control (data folders, .pkl files, etc.) |
| `tutorials/` | Directory | Contains all tutorial code organized by complexity categories |
| `logo/` | Directory | Contains the PyTorch logo used in the README |

Sources: [README.md:1-5](), [.gitignore:1-6]()

## Tutorial Categories

The tutorials are organized into four main categories that follow a logical progression from basic to advanced concepts:

### 01-basics
Contains fundamental PyTorch concepts and simple models:
- `pytorch_basics/` - Introduction to PyTorch tensor operations and autograd
- `linear_regression/` - Linear regression implementation
- `logistic_regression/` - Logistic regression for MNIST classification
- `feedforward_neural_network/` - Simple feedforward neural network

### 02-intermediate
Contains more complex neural network architectures:
- `convolutional_neural_network/` - CNN for image classification
- `deep_residual_network/` - ResNet architecture implementation
- `recurrent_neural_network/` - RNN for sequence data
- `bidirectional_recurrent_neural_network/` - Bidirectional RNN implementation
- `language_model/` - RNN-based language model

### 03-advanced
Contains sophisticated models and applications:
- `generative_adversarial_network/` - GAN for image generation
- `variational_autoencoder/` - VAE for generative modeling
- `neural_style_transfer/` - Neural style transfer implementation
- `image_captioning/` - CNN-RNN architecture for image captioning

### 04-utils
Contains utility tools:
- `tensorboard/` - TensorBoard integration for PyTorch

Sources: [README.md:12-32]()

## Directory Structure Diagram

The following diagram shows the detailed directory structure of the tutorials:

```mermaid
graph TD
    tutorials["tutorials/"]
    
    tutorials --> basics["01-basics/"]
    tutorials --> intermediate["02-intermediate/"]
    tutorials --> advanced["03-advanced/"]
    tutorials --> utils["04-utils/"]
    
    basics --> basic1["pytorch_basics/main.py"]
    basics --> basic2["linear_regression/main.py"]
    basics --> basic3["logistic_regression/main.py"]
    basics --> basic4["feedforward_neural_network/main.py"]
    
    intermediate --> int1["convolutional_neural_network/main.py"]
    intermediate --> int2["deep_residual_network/main.py"]
    intermediate --> int3["recurrent_neural_network/main.py"]
    intermediate --> int4["bidirectional_recurrent_neural_network/main.py"]
    intermediate --> int5["language_model/main.py"]
    
    advanced --> adv1["generative_adversarial_network/main.py"]
    advanced --> adv2["variational_autoencoder/main.py"]
    advanced --> adv3["neural_style_transfer/"]
    advanced --> adv4["image_captioning/"]
    
    adv3 --> nst1["main.py"]
    adv3 --> nst2["utils.py"]
    
    adv4 --> ic1["build_vocab.py"]
    adv4 --> ic2["model.py"]
    adv4 --> ic3["train.py"]
    adv4 --> ic4["sample.py"]
    adv4 --> ic5["data_loader.py"]
    adv4 --> ic6["resize.py"]
    
    utils --> util1["tensorboard/"]
    util1 --> tb1["logger.py"]
    util1 --> tb2["main.py"]
```

Sources: [README.md:12-32]()

## Tutorial File Organizations

The repository exhibits two primary file organization patterns, depending on tutorial complexity:

### Single-File Organization (Basic and Intermediate)

Most basic and intermediate tutorials use a single-file structure where all code is contained in a `main.py` file. This file typically follows a standard organization:

```mermaid
graph TD
    main["main.py"]
    
    main --> imports["Import Statements"]
    imports --> device["Device Configuration"]
    device --> hyper["Hyperparameters"]
    hyper --> data["Data Loading"]
    data --> model_def["Model Definition"]
    model_def --> criterion["Loss Function"]
    criterion --> optimizer["Optimizer"]
    optimizer --> train["Training Loop"]
    train --> test["Testing/Evaluation"]
```

For example, in the Logistic Regression tutorial (`tutorials/01-basics/logistic_regression/main.py`), all components from model definition to training loop are contained in a single file.

Sources: [README.md:15]()

### Multi-File Organization (Advanced)

Advanced tutorials like Image Captioning use a multi-file structure that separates system components:

```mermaid
graph TD
    ic["tutorials/03-advanced/image_captioning/"]
    
    ic --> bv["build_vocab.py"]
    ic --> model["model.py"]
    ic --> train["train.py"]
    ic --> sample["sample.py"]
    ic --> dl["data_loader.py"]
    ic --> resize["resize.py"]
    
    model --> encoder["EncoderCNN Class"]
    model --> decoder["DecoderRNN Class"]
    
    bv --> vocabulary["Vocabulary Building"]
    
    dl --> dataset["Data Processing"]
    
    train --> training["Model Training Loop"]
    
    sample --> inference["Caption Generation"]
```

This organization separates distinct system components into dedicated files:
- `model.py` - Neural network architecture definitions
- `data_loader.py` - Dataset loading and preprocessing
- `train.py` - Training loop implementation
- `sample.py` - Inference/generation code

Sources: [README.md:29]()

## Common Code Architecture Patterns

### Model Definition Pattern

Models in this repository consistently follow the PyTorch module pattern:

```mermaid
graph TD
    nn["torch.nn.Module"]
    model["Custom Model Class"]
    
    nn --> model
    
    model --> init["__init__: Define layers"]
    model --> forward["forward: Process inputs"]
    
    init --> layers["nn.Linear, nn.Conv2d, etc."]
    forward --> process["Process through layers"]
    process --> output["Return output"]
```

For example, in the CNN tutorial, the ConvNet class inherits from nn.Module and implements the initialization and forward methods to define the model architecture.

Sources: [README.md:19]()

### Training Loop Pattern

Training implementations follow a consistent pattern across tutorials:

```mermaid
graph TD
    setup["Model, Loss, Optimizer Setup"]
    epochs["for epoch in range(num_epochs)"]
    batches["for i, (images, labels) in enumerate(data_loader)"]
    zero_grad["optimizer.zero_grad()"]
    forward["outputs = model(images)"]
    loss["loss = criterion(outputs, labels)"]
    backward["loss.backward()"]
    step["optimizer.step()"]
    
    setup --> epochs
    epochs --> batches
    batches --> zero_grad
    zero_grad --> forward
    forward --> loss
    loss --> backward
    backward --> step
    step --> batches
```

This pattern is consistent across tutorials, with variations based on model complexity and task requirements.

Sources: Various tutorial main.py files

## Running Tutorials

All tutorials follow a consistent execution pattern:

```mermaid
graph LR
    clone["git clone https://github.com/yunjey/pytorch-tutorial.git"]
    cd["cd pytorch-tutorial/tutorials/PATH_TO_PROJECT"]
    run["python main.py"]
    
    clone --> cd
    cd --> run
```

This standardized approach makes it easy to run any tutorial in the repository.

Sources: [README.md:38-42]()

## Dependencies Management

The repository has minimal external dependencies:
- Python 2.7 or 3.5+
- PyTorch 0.4.0+

Each tutorial is designed to be self-contained with these core dependencies. The `.gitignore` file excludes data directories, ensuring datasets are downloaded automatically when running the tutorials.

Sources: [README.md:46-48](), [.gitignore:1-6]()

## Conclusion

The PyTorch Tutorials repository follows a clear, hierarchical organization that categorizes tutorials by complexity level. This structure provides a systematic path from basic PyTorch concepts to advanced deep learning applications. Each tutorial follows consistent code organization patterns, making it easy to understand the implementation of different neural network architectures and techniques. The repository's organization facilitates both sequential learning and targeted study of specific deep learning topics.

---

# Page: Learning Path

# Learning Path

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document outlines the recommended progression through the PyTorch tutorials repository, providing a structured learning path from basic PyTorch operations to advanced deep learning implementations. It guides you through a logical sequence of tutorials designed to build your knowledge incrementally.

For specific information about the repository's file structure, refer to [Repository Structure](#1.1). For installation and setup instructions, see [Setup and Requirements](#1.3).

## Learning Progression Overview

The tutorials in this repository follow a carefully designed progression that builds foundational knowledge before tackling more complex concepts. The following diagram illustrates the recommended learning path:

```mermaid
flowchart LR
    start(["Start Here"]) --> basics["PyTorch Basics"]
    
    subgraph "Stage 1: Fundamentals"
        basics --> linear["Linear Regression"]
        linear --> logistic["Logistic Regression"]
        logistic --> ffnn["Feedforward Neural Network"]
    end
    
    subgraph "Stage 2: Intermediate Models"
        ffnn --> cnn["Convolutional Neural Network"]
        ffnn --> rnn["Recurrent Neural Network"]
        rnn --> brnn["Bidirectional RNN"]
        rnn --> lm["Language Model (RNN-LM)"]
        cnn --> resnet["Deep Residual Network"]
    end
    
    subgraph "Stage 3: Advanced Models"
        cnn & rnn --> imgcap["Image Captioning (CNN-RNN)"]
        cnn --> nst["Neural Style Transfer"]
        ffnn --> gan["Generative Adversarial Networks"]
        ffnn --> vae["Variational Auto-Encoder"]
    end
    
    tb["TensorBoard Utils"] -.-> "Stage 1: Fundamentals"
    tb -.-> "Stage 2: Intermediate Models"
    tb -.-> "Stage 3: Advanced Models"
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [README.md:10-32]()

## Stage 1: PyTorch Fundamentals

Start your learning journey with the fundamental building blocks of PyTorch and basic neural network models. This stage establishes core concepts that all subsequent tutorials build upon.

### 1. PyTorch Basics

Begin with the PyTorch Basics tutorial to learn essential tensor operations, autograd functionality, and the PyTorch computational graph. This tutorial covers:

- Creating and manipulating tensors
- Computing gradients with autograd
- Building computational graphs
- Basic optimization principles

**Tutorial**: `tutorials/01-basics/pytorch_basics/main.py`

### 2. Linear Regression

After understanding the basics, progress to implementing a simple linear regression model. This tutorial introduces:

- Defining a linear model
- Training with gradient descent
- Loss function implementation
- Manual parameter updates

**Tutorial**: `tutorials/01-basics/linear_regression/main.py`

### 3. Logistic Regression

Build on your linear regression knowledge to implement logistic regression for classification tasks:

- Binary classification fundamentals
- Applying the sigmoid activation function
- Using optimization algorithms in PyTorch
- Training on the MNIST dataset

**Tutorial**: `tutorials/01-basics/logistic_regression/main.py`

### 4. Feedforward Neural Network

Complete your fundamental training with a fully-connected neural network:

- Multi-layer network architectures
- Non-linear activation functions
- Implementing hidden layers
- Training deep networks

**Tutorial**: `tutorials/01-basics/feedforward_neural_network/main.py`

## Stage 2: Intermediate Architectures

After mastering the fundamentals, proceed to specialized neural network architectures for different data types and applications.

The following diagram illustrates how the fundamental concepts branch into specialized architectures:

```mermaid
graph TD
    subgraph "Architecture Progression"
        fnn["Feedforward Neural Network"]
        
        subgraph "Computer Vision Path"
            cnn["Convolutional Neural Network"]
            cnn --> resnet["Deep Residual Network"]
        end
        
        subgraph "Sequence Processing Path"
            rnn["Recurrent Neural Network"]
            rnn --> brnn["Bidirectional RNN"]
            rnn --> lm["Language Model (RNN-LM)"]
        end
        
        fnn --> cnn
        fnn --> rnn
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [README.md:18-23]()

### 1. Convolutional Neural Network

Start with CNNs to learn how to process image data:

- Convolutional layers and filters
- Pooling operations
- Feature extraction from images
- Image classification with MNIST

**Tutorial**: `tutorials/02-intermediate/convolutional_neural_network/main.py`

### 2. Deep Residual Network

Progress to more advanced CNN architectures with ResNet:

- Residual connections
- Deep network training techniques
- Addressing vanishing gradients
- CIFAR-10 image classification

**Tutorial**: `tutorials/02-intermediate/deep_residual_network/main.py`

### 3. Recurrent Neural Network

Learn how to process sequential data with RNNs:

- Sequential data processing
- Hidden state dynamics
- Backpropagation through time
- Sequence classification

**Tutorial**: `tutorials/02-intermediate/recurrent_neural_network/main.py`

### 4. Bidirectional Recurrent Neural Network

Extend your RNN knowledge with bidirectional processing:

- Forward and backward sequence processing
- Combining bidirectional outputs
- Capturing context from both directions
- Improved sequence modeling

**Tutorial**: `tutorials/02-intermediate/bidirectional_recurrent_neural_network/main.py`

### 5. Language Model (RNN-LM)

Apply RNNs to natural language processing:

- Statistical language modeling
- Text generation techniques
- Word embedding representations
- Training on the Penn Treebank dataset

**Tutorial**: `tutorials/02-intermediate/language_model/main.py`

## Stage 3: Advanced Models

With a strong foundation in both fundamental and intermediate concepts, you're ready to tackle advanced deep learning models and applications.

The following diagram shows how the advanced models utilize concepts from earlier stages:

```mermaid
graph TD
    subgraph "Advanced Applications"
        cnn["Convolutional Neural Network"]
        rnn["Recurrent Neural Network"]
        ffnn["Feedforward Neural Network"]
        
        ffnn --> gan["Generative Adversarial Network"]
        ffnn --> vae["Variational Auto-Encoder"]
        
        cnn --> nst["Neural Style Transfer"]
        
        cnn --> ic_enc["Image Captioning: Encoder"]
        rnn --> ic_dec["Image Captioning: Decoder"]
        ic_enc --> ic["Complete Image Captioning System"]
        ic_dec --> ic
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [README.md:25-29]()

### 1. Generative Adversarial Networks

Learn to generate new data with adversarial training:

- Generator and discriminator networks
- Adversarial training process
- Image generation techniques
- Generating MNIST-like digits

**Tutorial**: `tutorials/03-advanced/generative_adversarial_network/main.py`

### 2. Variational Auto-Encoder

Explore generative modeling with probabilistic autoencoders:

- Encoder-decoder architecture
- Latent space representations
- Variational inference
- Generative capabilities

**Tutorial**: `tutorials/03-advanced/variational_autoencoder/main.py`

### 3. Neural Style Transfer

Combine content and style from different images:

- Feature extraction with pretrained CNNs
- Content and style representations
- Gram matrices for style transfer
- Optimization for artistic transfer

**Tutorial**: `tutorials/03-advanced/neural_style_transfer/`

### 4. Image Captioning (CNN-RNN)

Master the combination of vision and language models:

- CNN-based image encoder
- RNN-based caption decoder
- Attention mechanisms
- End-to-end training

The image captioning system combines multiple architectural components:

```mermaid
graph TD
    img["Input Image"] --> encoder["EncoderCNN"]
    encoder --> features["Feature Vector"]
    features --> decoder["DecoderRNN"]
    vocab["Vocabulary"] --> decoder
    decoder --> caption["Generated Caption"]
    
    subgraph "Image Captioning Flow"
        build["build_vocab.py"] --> vocab
        sample["sample.py"] -.-> img
        sample -.-> caption
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

**Tutorial**: `tutorials/03-advanced/image_captioning/`

Sources: [README.md:29]()

## Utility Tools

Throughout your learning journey, leverage PyTorch's utility tools to visualize and monitor your models.

### TensorBoard in PyTorch

Learn to use TensorBoard for visualizing:

- Training and validation metrics
- Model architectures
- Embedding visualizations
- Feature maps and distributions

**Tutorial**: `tutorials/04-utils/tensorboard/`

Sources: [README.md:31-32]()

## Recommended Study Duration

The following table provides a suggested timeframe for each section of the learning path:

| Learning Stage | Recommended Duration | Prerequisites |
|----------------|----------------------|---------------|
| PyTorch Basics | 1-2 days | Python knowledge |
| Linear Regression | 1 day | PyTorch Basics |
| Logistic Regression | 1-2 days | Linear Regression |
| Feedforward Neural Network | 2-3 days | Logistic Regression |
| Convolutional Neural Network | 3-5 days | Feedforward Neural Network |
| Deep Residual Network | 3-4 days | CNN |
| Recurrent Neural Network | 3-5 days | Feedforward Neural Network |
| Bidirectional RNN | 2-3 days | RNN |
| Language Model | 3-5 days | RNN |
| GAN | 4-7 days | CNN, Feedforward NN |
| Variational Auto-Encoder | 3-5 days | CNN, Feedforward NN |
| Neural Style Transfer | 3-5 days | CNN |
| Image Captioning | 5-7 days | CNN, RNN |
| TensorBoard in PyTorch | 1-2 days | Any tutorial |

Sources: [README.md:10-32]()

## Additional Learning Resources

To complement the tutorials in this repository, consider these additional learning resources:

1. [Official PyTorch Tutorial](http://pytorch.org/tutorials/beginner/deep_learning_60min_blitz.html) - Recommended before starting this learning path
2. PyTorch documentation for in-depth API references
3. Research papers related to the advanced model implementations

Sources: [README.md:5]()

---

# Page: Setup and Requirements

# Setup and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document outlines the necessary setup and requirements for running the PyTorch tutorials in this repository. It covers the required dependencies, installation process, and instructions for setting up and executing the tutorials. For information about the structure of the tutorials, see [Repository Structure](#1.1), and for guidance on progressing through the tutorials, refer to [Learning Path](#1.2).

## Dependencies

According to the repository documentation, the following dependencies are required to run the tutorials:

| Dependency | Required Version |
|------------|------------------|
| Python     | 2.7 or 3.5+      |
| PyTorch    | 0.4.0+           |

Sources: [README.md:46-48]()

### Dependency Diagram

```mermaid
graph TD
    A["Python Environment"] --> B["PyTorch Library"]
    B --> C["Tutorial Execution"]
    
    subgraph "Python Options"
        A1["Python 2.7"] --> A
        A2["Python 3.5+"] --> A
    end
    
    subgraph "PyTorch Requirement"
        B1["PyTorch 0.4.0+"] --> B
    end
    
    subgraph "Tutorial Entry Point"
        C1["main.py"] --> C
    end
```

Sources: [README.md:46-48]()

## Installation Process

### Python Installation

The repository recommends using Python from Anaconda, which provides a comprehensive package management system and includes many scientific computing packages.

1. Download Python from the Anaconda distribution: [https://www.continuum.io/downloads](https://www.continuum.io/downloads)
2. Install either Python 2.7 or Python 3.5+ based on your preference
3. Follow the installation instructions for your operating system

### PyTorch Installation

After installing Python, install PyTorch:

1. Visit the PyTorch website: [http://pytorch.org/](http://pytorch.org/)
2. Select your preferences (OS, package manager, Python version, CUDA version if applicable)
3. Run the provided installation command (typically using pip or conda)

### Installation and Execution Workflow

```mermaid
flowchart LR
    A["Install Python"] --> B["Install PyTorch"]
    B --> C["Clone Repository"]
    C --> D["Navigate to Tutorial"]
    D --> E["Run main.py"]
    
    subgraph "Command Examples"
        cmd1["# Install PyTorch\npip install torch"]
        cmd2["# Clone Repository\ngit clone https://github.com/yunjey/pytorch-tutorial.git"]
        cmd3["# Navigate to Tutorial\ncd pytorch-tutorial/tutorials/PATH_TO_PROJECT"]
        cmd4["# Run Tutorial\npython main.py"]
    end
    
    B -.-> cmd1
    C -.-> cmd2
    D -.-> cmd3
    E -.-> cmd4
```

Sources: [README.md:37-42](), [README.md:46-48]()

## Repository Setup

To get started with the tutorials, follow these steps:

1. Clone the repository using Git:
   ```bash
   git clone https://github.com/yunjey/pytorch-tutorial.git
   ```

2. Navigate to the specific tutorial directory:
   ```bash
   cd pytorch-tutorial/tutorials/PATH_TO_PROJECT
   ```

3. Execute the tutorial:
   ```bash
   python main.py
   ```

Where `PATH_TO_PROJECT` should be replaced with the path to the specific tutorial you want to run (e.g., `01-basics/pytorch_basics`).

Sources: [README.md:37-42]()

## Tutorial Directory Structure

The tutorials are organized into four main categories of increasing complexity, each containing multiple tutorial projects:

```mermaid
graph TD
    A["pytorch-tutorial/"] --> B["tutorials/"]
    B --> C["01-basics/"]
    B --> D["02-intermediate/"]
    B --> E["03-advanced/"]
    B --> F["04-utils/"]
    
    C --> C1["pytorch_basics/main.py"]
    C --> C2["linear_regression/main.py"]
    C --> C3["logistic_regression/main.py"]
    C --> C4["feedforward_neural_network/main.py"]
    
    D --> D1["convolutional_neural_network/main.py"]
    D --> D2["deep_residual_network/main.py"]
    D --> D3["recurrent_neural_network/main.py"]
    D --> D4["bidirectional_recurrent_neural_network/main.py"]
    D --> D5["language_model/main.py"]
    
    E --> E1["generative_adversarial_network/main.py"]
    E --> E2["variational_autoencoder/main.py"]
    E --> E3["neural_style_transfer/"]
    E --> E4["image_captioning/"]
    
    F --> F1["tensorboard/"]
```

Sources: [README.md:10-32]()

## Running Tutorials

Each tutorial follows a consistent structure with a `main.py` file that serves as the entry point. The execution process is illustrated below:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Navigate to Tutorial Directory"]
    B --> C["Execute main.py"]
    C --> D["Observe Results"]
    
    subgraph "Example Path"
        repo["pytorch-tutorial/"]
        repo --> tuts["tutorials/"]
        tuts --> basic["01-basics/"]
        basic --> pyt["pytorch_basics/"]
        pyt --> main["main.py"]
    end
    
    B -.-> pyt
    C -.-> main
```

Sources: [README.md:37-42]()

## Recommended Preparation

Before starting these tutorials, it is recommended to complete the [Official PyTorch Tutorial](http://pytorch.org/tutorials/beginner/deep_learning_60min_blitz.html) to gain a basic understanding of PyTorch concepts.

Sources: [README.md:5]()

## License Information

All code in this repository is available under the MIT License, which allows for free use, modification, and distribution with proper attribution.

Sources: [LICENSE:1-21]()

---

# Page: PyTorch Basics

# PyTorch Basics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorials/01-basics/pytorch_basics/main.py](tutorials/01-basics/pytorch_basics/main.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of fundamental PyTorch concepts and operations essential for building deep learning models. It covers tensor operations, automatic differentiation (autograd), data loading techniques, model creation, and the basic PyTorch workflow. This page serves as the foundation for understanding more complex models covered in later tutorials. For specific model implementations, see [Logistic Regression](#2.3).

## Core PyTorch Concepts

PyTorch is built around several key components that work together to enable efficient deep learning development:

```mermaid
flowchart TD
    A["Tensors"] --> B["Autograd"]
    B --> C["Neural Network Modules"]
    A --> D["Data Loading Utilities"]
    C --> E["Optimizers"]
    D --> F["Dataset Classes"]
    
    A --> G["Model Building"]
    B --> G
    C --> G
    E --> G
    F --> G
    
    G --> H["Model Training"]
    H --> I["Model Saving/Loading"]
```

Sources: [tutorials/01-basics/pytorch_basics/main.py:25-39](), [tutorials/01-basics/pytorch_basics/main.py:46-83]()

## Tensor Operations and Autograd

### Tensors

Tensors are the fundamental data structure in PyTorch, similar to NumPy arrays but with additional capabilities for GPU acceleration and automatic differentiation. 

```mermaid
flowchart LR
    A["Tensor Creation"] --> B["Computation"]
    B --> C["Backpropagation"]
    C --> D["Gradient Access"]
    
    subgraph "Tensor Creation Methods"
        A1["torch.tensor()"]
        A2["torch.randn()"]
        A3["torch.from_numpy()"]
    end
    
    subgraph "Gradient Properties"
        D1["tensor.grad"]
        D2["requires_grad=True"]
    end
    
    A1 --> A
    A2 --> A
    A3 --> A
    D --> D1
    A --> D2
```

Sources: [tutorials/01-basics/pytorch_basics/main.py:25-28](), [tutorials/01-basics/pytorch_basics/main.py:47-48](), [tutorials/01-basics/pytorch_basics/main.py:90-97]()

### Autograd Example

PyTorch's autograd system automatically computes gradients for all tensors with `requires_grad=True`. The following example demonstrates a simple computation and gradient calculation:

1. Create tensors with `requires_grad=True`
2. Build a computational graph
3. Perform forward computation
4. Call `.backward()` to compute gradients
5. Access gradients via `.grad` attribute

In the basic example, we can see how gradients are calculated for a simple linear function:

```mermaid
flowchart LR
    x["x = 1.0"] --> mul["*"]
    w["w = 2.0"] --> mul
    mul --> add["+"]
    b["b = 3.0"] --> add
    add --> y["y = 5.0"]
    
    subgraph "Backward Pass (Gradients)"
        dx["x.grad = 2.0"]
        dw["w.grad = 1.0"]
        db["b.grad = 1.0"]
    end
```

Sources: [tutorials/01-basics/pytorch_basics/main.py:25-39]()

### Neural Network and Optimization

PyTorch provides high-level modules for building neural networks through the `torch.nn` package and optimizers through `torch.optim`:

```mermaid
flowchart TD
    A["Input Tensors"] --> B["Neural Network Layer\n(nn.Linear)"]
    B --> C["Predictions"]
    C --> D["Loss Function\n(nn.MSELoss)"]
    D --> E["Backward Pass\n(loss.backward())"]
    E --> F["Optimizer Step\n(optimizer.step())"]
    F --> G["Zero Gradients\n(optimizer.zero_grad())"]
    G -->|Next iteration| B
```

Sources: [tutorials/01-basics/pytorch_basics/main.py:46-83]()

## Data Handling in PyTorch

### Converting Between NumPy and PyTorch

PyTorch provides seamless interoperability with NumPy:

| Operation | Code Example |
|-----------|--------------|
| NumPy to PyTorch | `torch.from_numpy(numpy_array)` |
| PyTorch to NumPy | `tensor.numpy()` |

Sources: [tutorials/01-basics/pytorch_basics/main.py:90-97]()

### Data Loading Pipeline

PyTorch offers efficient data loading utilities through the `torch.utils.data` module:

```mermaid
flowchart LR
    A["Dataset Class"] --> B["DataLoader"]
    B --> C["Iterator"]
    C --> D["Mini-batches"]
    
    subgraph "Dataset Types"
        A1["Built-in Datasets\ntorchvision.datasets"]
        A2["Custom Datasets\ntorch.utils.data.Dataset"]
    end
    
    A1 --> A
    A2 --> A
```

The typical data loading process involves:

1. Creating or loading a dataset (built-in or custom)
2. Configuring a DataLoader with batch size and shuffling options
3. Iterating through the DataLoader to get mini-batches

Sources: [tutorials/01-basics/pytorch_basics/main.py:104-129](), [tutorials/01-basics/pytorch_basics/main.py:136-156]()

### Custom Dataset Implementation

For custom datasets, you need to implement a class that inherits from `torch.utils.data.Dataset` with three key methods:

```mermaid
classDiagram
    class Dataset {
        <<interface>>
        __init__()
        __getitem__(index)
        __len__()
    }
    
    class CustomDataset {
        __init__() : Initialize file paths
        __getitem__(index) : Load and process one item
        __len__() : Return dataset size
    }
    
    Dataset <|-- CustomDataset
```

Sources: [tutorials/01-basics/pytorch_basics/main.py:136-156]()

## Working with Models

### Using Pretrained Models

PyTorch provides access to pretrained models through libraries like `torchvision`:

```mermaid
flowchart TD
    A["Import Pretrained Model\ntorchvision.models"] --> B["Freeze Parameters\nparam.requires_grad = False"]
    B --> C["Replace Classification Layer\nmodel.fc = nn.Linear(...)"]
    C --> D["Forward Pass\noutputs = model(images)"]
```

Sources: [tutorials/01-basics/pytorch_basics/main.py:163-176]()

### Saving and Loading Models

PyTorch offers two main approaches to save and load models:

| Approach | Save | Load | Notes |
|----------|------|------|-------|
| Entire Model | `torch.save(model, 'model.ckpt')` | `model = torch.load('model.ckpt')` | Saves the entire model structure with parameters |
| Parameters Only | `torch.save(model.state_dict(), 'params.ckpt')` | `model.load_state_dict(torch.load('params.ckpt'))` | Recommended approach, more flexible |

Sources: [tutorials/01-basics/pytorch_basics/main.py:183-189]()

## PyTorch Workflow

The complete PyTorch workflow combines all the concepts above into a typical deep learning pipeline:

```mermaid
flowchart TD
    A["Data Preparation\nDataset & DataLoader"] --> B["Model Definition\nnn.Module or Pretrained"]
    B --> C["Loss Function & Optimizer\nnn.Loss & optim.Optimizer"]
    C --> D["Training Loop"]
    D --> E["Model Evaluation"]
    E --> F["Model Saving\ntorch.save()"]
    
    subgraph "Training Loop"
        D1["Forward Pass"]
        D2["Loss Calculation"]
        D3["Backward Pass\nloss.backward()"]
        D4["Optimizer Step\noptimizer.step()"]
        D5["Zero Gradients\noptimizer.zero_grad()"]
    end
    
    D1 --> D2 --> D3 --> D4 --> D5
    D5 -->|Next batch| D1
```

The training workflow includes:

1. Prepare data with appropriate datasets and data loaders
2. Define model architecture (custom or pretrained)
3. Configure loss function and optimizer
4. Implement training loop with forward pass, loss calculation, backward pass, and parameter updates
5. Evaluate model performance
6. Save model for later use

Sources: [tutorials/01-basics/pytorch_basics/main.py:46-83](), [tutorials/01-basics/pytorch_basics/main.py:104-129](), [tutorials/01-basics/pytorch_basics/main.py:163-189]()

## Table of Contents in the Tutorial Code

The PyTorch Basics tutorial code is organized into seven sections as indicated in the source file:

| Section | Content | Line Numbers |
|---------|---------|--------------|
| 1 | Basic autograd example 1 | 25-39 |
| 2 | Basic autograd example 2 | 46-83 |
| 3 | Loading data from numpy | 90-97 |
| 4 | Input pipeline | 104-129 |
| 5 | Input pipeline for custom dataset | 136-156 |
| 6 | Pretrained model | 163-176 |
| 7 | Save and load model | 183-189 |

Sources: [tutorials/01-basics/pytorch_basics/main.py:8-18]()

This tutorial provides a comprehensive introduction to PyTorch fundamentals, which serve as building blocks for more advanced deep learning models covered in subsequent tutorials.

---

# Page: Tensors and Autograd

# Tensors and Autograd

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorials/01-basics/pytorch_basics/main.py](tutorials/01-basics/pytorch_basics/main.py)

</details>



This document explains PyTorch's tensor operations and automatic differentiation system (autograd), which form the foundation of deep learning computations in PyTorch. For information about loading and preprocessing data, see [Data Loading and Preprocessing](#2.2), and for implementing a complete model, see [Logistic Regression](#2.3).

## Introduction

PyTorch's core components, tensors and autograd, provide the building blocks for constructing and training neural networks. Tensors are multi-dimensional arrays similar to NumPy's ndarray but with GPU acceleration capabilities. Autograd is PyTorch's automatic differentiation engine that tracks operations on tensors and computes gradients automatically.

## PyTorch Tensors

Tensors are the fundamental data structure in PyTorch, representing data and model parameters.

### Tensor Creation and Properties

Tensors can be created in multiple ways:

| Method | Description | Example |
|--------|-------------|---------|
| `torch.tensor()` | Create tensor directly from data | `x = torch.tensor(1., requires_grad=True)` |
| `torch.randn()` | Create tensor with random values | `x = torch.randn(10, 3)` |
| `torch.from_numpy()` | Convert NumPy array to tensor | `y = torch.from_numpy(np_array)` |

When creating tensors for parameters that need gradients, set `requires_grad=True` to enable tracking of operations for autograd.

```python
# Create tensors
x = torch.tensor(1., requires_grad=True)  # Scalar tensor with gradient tracking
w = torch.tensor(2., requires_grad=True)  # Weight tensor
b = torch.tensor(3., requires_grad=True)  # Bias tensor
```

Sources: [tutorials/01-basics/pytorch_basics/main.py:25-28]()

### Tensor Operations

PyTorch supports a wide range of operations on tensors, including:
- Arithmetic operations (addition, multiplication, etc.)
- Linear algebra operations (dot product, matrix multiplication)
- Reshaping and indexing operations

```python
# Simple tensor arithmetic
y = w * x + b    # Linear transformation: y = 2 * x + 3
```

Sources: [tutorials/01-basics/pytorch_basics/main.py:31]()

### Converting Between Tensors and NumPy Arrays

PyTorch provides seamless interoperability with NumPy:

```python
# NumPy to PyTorch conversion
x = np.array([[1, 2], [3, 4]])
y = torch.from_numpy(x)

# PyTorch to NumPy conversion
z = y.numpy()
```

Sources: [tutorials/01-basics/pytorch_basics/main.py:90-97]()

## Computational Graph and Autograd

### Computational Graph Concept

When you perform operations on tensors with `requires_grad=True`, PyTorch constructs a computational graph that tracks these operations.

**Computational Graph Representation**

```mermaid
flowchart LR
    A["x (input)"] --> C["y = w * x + b"]
    B["w (weight)"] --> C
    D["b (bias)"] --> C
    C --> E["loss function"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
```

In this graph, each node represents a tensor, and each edge represents an operation. PyTorch maintains this graph structure to compute gradients during backpropagation.

Sources: [tutorials/01-basics/pytorch_basics/main.py:25-31]()

### Automatic Differentiation with Autograd

Autograd is PyTorch's automatic differentiation engine that computes gradients of tensors with respect to other tensors.

**Autograd Workflow**

```mermaid
sequenceDiagram
    participant T as "Tensor Creation"
    participant F as "Forward Pass"
    participant B as "Backward Pass"
    participant G as "Gradient Access"
    participant U as "Parameter Update"
    
    T->>F: Create tensors with requires_grad=True
    Note over F: Build computational graph during computation
    F->>B: Compute loss value
    B->>G: Call loss.backward()
    G->>U: Access gradients via tensor.grad
    U->>F: Update parameters using gradients
    
    Note over T,U: Autograd tracks operations and computes gradients automatically
```

The process follows these steps:
1. Create tensors with `requires_grad=True`
2. Build a computational graph through operations
3. Compute the output value (e.g., loss)
4. Call `.backward()` on the output to compute gradients
5. Access gradients via `.grad` attribute of tensors
6. Update parameters using these gradients

Sources: [tutorials/01-basics/pytorch_basics/main.py:25-39]()

### Basic Autograd Example

```python
# Create tensors
x = torch.tensor(1., requires_grad=True)
w = torch.tensor(2., requires_grad=True)
b = torch.tensor(3., requires_grad=True)

# Forward pass: build computational graph
y = w * x + b    # y = 2 * 1 + 3 = 5

# Backward pass: compute gradients
y.backward()

# Access gradients
print(x.grad)    # x.grad = 2 (∂y/∂x = w = 2)
print(w.grad)    # w.grad = 1 (∂y/∂w = x = 1)
print(b.grad)    # b.grad = 1 (∂y/∂b = 1)
```

This example demonstrates how autograd computes partial derivatives:
- ∂y/∂x = 2 (derivative of y with respect to x is w)
- ∂y/∂w = 1 (derivative of y with respect to w is x)
- ∂y/∂b = 1 (derivative of y with respect to b is 1)

Sources: [tutorials/01-basics/pytorch_basics/main.py:25-39]()

## Neural Network Training with Autograd

### Training Workflow

The following diagram illustrates the complete training workflow using tensors and autograd:

```mermaid
graph TD
    A["Create tensors with requires_grad=True"] --> B["Define model (nn.Module)"]
    B --> C["Forward pass to get predictions"]
    C --> D["Compute loss"]
    D --> E["Call loss.backward()"]
    E --> F["Access gradients via .grad"]
    F --> G["Update parameters using optimizer"]
    G --> H["Zero gradients with optimizer.zero_grad()"]
    H --> C

    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
```

Sources: [tutorials/01-basics/pytorch_basics/main.py:46-83]()

### Complete Training Example

```python
# Create sample data
x = torch.randn(10, 3)  # 10 samples, 3 features
y = torch.randn(10, 2)  # 10 samples, 2 outputs

# Build a fully connected layer
linear = nn.Linear(3, 2)  # 3 inputs, 2 outputs

# Define loss function and optimizer
criterion = nn.MSELoss()  # Mean Squared Error loss
optimizer = torch.optim.SGD(linear.parameters(), lr=0.01)  # Stochastic Gradient Descent

# Forward pass
pred = linear(x)

# Compute loss
loss = criterion(pred, y)

# Backward pass
loss.backward()

# Access gradients
print('dL/dw: ', linear.weight.grad)  # Gradient of loss w.r.t. weights
print('dL/db: ', linear.bias.grad)    # Gradient of loss w.r.t. bias

# Update parameters (1-step gradient descent)
optimizer.step()

# Check new loss
pred = linear(x)
new_loss = criterion(pred, y)
print('Loss after optimization step: ', new_loss.item())
```

This example demonstrates:
1. Creating a linear model with `nn.Linear`
2. Setting up a loss function (MSE) and optimizer (SGD)
3. Computing forward pass to get predictions
4. Calculating loss between predictions and targets
5. Computing gradients with `loss.backward()`
6. Updating parameters with `optimizer.step()`
7. Verifying loss reduction after parameter update

Sources: [tutorials/01-basics/pytorch_basics/main.py:46-83]()

## Key Components Relationship

The following diagram shows how tensors, autograd, and optimizers interact in PyTorch:

```mermaid
graph TD
    subgraph "PyTorch Core Components"
        T["torch.Tensor"] --> A["autograd.Function"]
        A --> G["tensor.grad"]
        G --> O["torch.optim"]
        O --> P["model.parameters()"]
        P --> T
    end
    
    subgraph "User Code"
        M["Model Definition"] --> F["Forward Pass"]
        F --> L["Loss Computation"]
        L --> B["Backward Pass (loss.backward())"]
        B --> U["Parameter Update (optimizer.step())"]
        U --> Z["Zero Gradients (optimizer.zero_grad())"]
        Z --> F
    end
    
    T --- M
    A --- B
    G --- U
    O --- U
    
    style T fill:white,stroke:black
    style A fill:white,stroke:black
    style G fill:white,stroke:black
    style O fill:white,stroke:black
    style P fill:white,stroke:black
    style M fill:white,stroke:black
    style F fill:white,stroke:black
    style L fill:white,stroke:black
    style B fill:white,stroke:black
    style U fill:white,stroke:black
    style Z fill:white,stroke:black
```

Sources: [tutorials/01-basics/pytorch_basics/main.py:25-83]()

## Manual vs. Automatic Parameter Updates

PyTorch allows both high-level and low-level approaches to parameter updates:

1. **High-level (recommended)**: Using optimizers

```python
optimizer = torch.optim.SGD(model.parameters(), lr=0.01)
optimizer.step()  # Update parameters based on current gradients
```

2. **Low-level**: Manual updates

```python
# Manual parameter update
linear.weight.data.sub_(0.01 * linear.weight.grad.data)  # w = w - lr * dL/dw
linear.bias.data.sub_(0.01 * linear.bias.grad.data)      # b = b - lr * dL/db
```

The high-level approach is recommended as optimizers implement various optimization algorithms and handle nuances like gradient clipping and learning rate scheduling.

Sources: [tutorials/01-basics/pytorch_basics/main.py:74-78]()

## Implementation Considerations

When working with tensors and autograd, keep these points in mind:

1. **Memory Management**: Call `optimizer.zero_grad()` before each backward pass to clear old gradients.
2. **Gradient Accumulation**: If not cleared, gradients accumulate through multiple backward passes.
3. **Graph Retention**: By default, the computation graph is freed after `backward()` is called, so you can only call it once unless you specify `retain_graph=True`.
4. **Detaching Tensors**: Use `tensor.detach()` to create a new tensor that shares data but doesn't require gradients.
5. **Computational Efficiency**: Operations on tensors with `requires_grad=True` are slightly slower due to the need to build the computational graph.

## Conclusion

Tensors and autograd form the foundation of neural network implementations in PyTorch. The tensor operations enable efficient numerical computations, while the autograd system simplifies gradient-based optimization by automating the calculation of derivatives. Together, these components enable the development of complex deep learning models with minimal boilerplate code.

For applying these concepts to build a complete model, see [Logistic Regression](#2.3), which demonstrates these principles in action.

---

# Page: Data Loading and Preprocessing

# Data Loading and Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorials/01-basics/pytorch_basics/main.py](tutorials/01-basics/pytorch_basics/main.py)

</details>



This document covers PyTorch's data loading utilities and preprocessing capabilities, which are essential components for efficiently feeding data into neural network models. It explains how to convert between NumPy arrays and PyTorch tensors, load built-in datasets, create custom datasets, and build efficient data processing pipelines.

For information about tensors and automatic differentiation, see [Tensors and Autograd](#2.1). For implementing models like logistic regression using these data loading techniques, see [Logistic Regression](#2.3).

## Converting Between NumPy Arrays and PyTorch Tensors

PyTorch provides seamless interoperability with NumPy, allowing easy conversion between NumPy arrays and PyTorch tensors.

```mermaid
flowchart LR
    A["NumPy Array"] -->|"torch.from_numpy()"| B["PyTorch Tensor"]
    B -->|".numpy()"| A
```

**Example conversion:**
- Use `torch.from_numpy()` to convert NumPy arrays to PyTorch tensors
- Use tensor's `.numpy()` method to convert tensors back to NumPy arrays

Sources: [tutorials/01-basics/pytorch_basics/main.py:90-97]()

## Standard Dataset Loading

PyTorch provides the `torchvision.datasets` module to easily load common computer vision datasets like CIFAR-10, MNIST, and others.

```mermaid
flowchart TD
    A["Dataset Source (Files/Internet)"] -->|"download=True"| B["torchvision.datasets"]
    B -->|"transform=transforms.ToTensor()"| C["PyTorch Dataset"]
    C -->|"dataset[index]"| D["Single Data Item\n(image, label)"]
    C -->|"DataLoader"| E["Batched Data"]
```

**Standard Dataset Loading Process:**
1. Create a dataset instance with appropriate parameters
2. Specify transforms for preprocessing
3. Access individual items or create a DataLoader

Sources: [tutorials/01-basics/pytorch_basics/main.py:104-108]()

## The DataLoader Class

The `DataLoader` class is a powerful utility that handles batching, shuffling, and loading data in parallel using multiple workers.

```mermaid
flowchart LR
    A["PyTorch Dataset"] --> B["torch.utils.data.DataLoader"]
    B -->|"iter()"| C["DataLoader Iterator"]
    C -->|"next()"| D["Mini-batch\n(images, labels)"]
    B -->|"for images, labels in loader:"| E["Training Loop"]
```

**Key DataLoader Parameters:**
- `dataset`: The dataset from which to load data
- `batch_size`: Number of samples per batch
- `shuffle`: Whether to reshuffle data at every epoch
- `num_workers`: Number of subprocesses for data loading (not shown in example)

Sources: [tutorials/01-basics/pytorch_basics/main.py:116-129]()

## Creating Custom Datasets

For working with your own data, PyTorch allows you to create custom dataset classes by extending the `torch.utils.data.Dataset` class.

```mermaid
classDiagram
    class Dataset {
        <<abstract>>
        __getitem__(index)
        __len__()
    }
    class CustomDataset {
        __init__()
        __getitem__(index)
        __len__()
    }
    Dataset <|-- CustomDataset
    CustomDataset -- DataLoader : used by
```

**Custom Dataset Implementation:**
1. Extend `torch.utils.data.Dataset`
2. Implement `__init__` method to initialize data sources
3. Implement `__getitem__` method to return one sample
4. Implement `__len__` method to return the total sample count

Sources: [tutorials/01-basics/pytorch_basics/main.py:136-156]()

## Complete Data Processing Pipeline

The following diagram illustrates a complete data processing pipeline in PyTorch, from raw data to model training:

```mermaid
flowchart TD
    subgraph "Data Sources"
        A1["Image Files"]
        A2["NumPy Arrays"]
        A3["Standard Datasets"]
    end
    
    subgraph "Dataset Creation"
        B1["Custom Dataset"]
        B2["torchvision.datasets"]
        B3["torch.from_numpy()"]
    end
    
    subgraph "Preprocessing"
        C1["transforms.Compose"]
        C2["transforms.ToTensor"]
        C3["transforms.Normalize"]
        C4["Custom Transforms"]
    end
    
    subgraph "Data Loading"
        D["DataLoader\n(batch_size, shuffle, num_workers)"]
    end
    
    subgraph "Training Loop"
        E1["for images, labels in dataloader:"]
        E2["forward pass"]
        E3["backward pass"]
        E4["optimizer.step()"]
    end
    
    A1 --> B1
    A2 --> B3
    A3 --> B2
    
    B1 --> C1
    B2 --> C1
    B3 --> C1
    
    C1 --> C2
    C2 --> C3
    C3 --> C4
    
    C1 --> D
    C2 --> D
    C3 --> D
    C4 --> D
    
    D --> E1
    E1 --> E2
    E2 --> E3
    E3 --> E4
```

Sources: [tutorials/01-basics/pytorch_basics/main.py:104-129](), [tutorials/01-basics/pytorch_basics/main.py:136-156]()

## DataLoader Iteration Methods

There are two ways to iterate through a DataLoader:

```mermaid
flowchart LR
    A["DataLoader"] -->|"Method 1:\nManual Iteration"| B["data_iter = iter(loader)"]
    B --> C["images, labels = data_iter.next()"]
    
    A -->|"Method 2:\nAutomatic Iteration"| D["for images, labels in loader:"]
    D --> E["# Process batch"]
```

**Method 1: Manual Iteration**
- Create an iterator with `iter(dataloader)`
- Retrieve batches with `next()`
- Useful when you need more control over iteration

**Method 2: Automatic Iteration**
- Use a for loop to iterate through batches
- More concise and commonly used in training loops

Sources: [tutorials/01-basics/pytorch_basics/main.py:120-129]()

## Common Transforms for Data Preprocessing

PyTorch's `torchvision.transforms` module provides many common image transformations for preprocessing:

| Transform | Purpose |
|-----------|---------|
| `ToTensor()` | Converts PIL Image or NumPy array to tensor |
| `Normalize(mean, std)` | Normalizes tensor with mean and standard deviation |
| `Resize(size)` | Resizes the input to the given size |
| `RandomCrop(size)` | Crops the image at a random location |
| `RandomHorizontalFlip()` | Horizontally flips the image with probability 0.5 |
| `Compose([transforms])` | Composes several transforms together |

**Composing Transforms:**
- Use `transforms.Compose([transform1, transform2, ...])` to apply multiple transforms sequentially
- Transforms are applied in the order they are listed

Sources: [tutorials/01-basics/pytorch_basics/main.py:107]()

## Custom Dataset Implementation Details

When implementing a custom dataset, the three required methods serve the following purposes:

```mermaid
flowchart TB
    subgraph "CustomDataset"
        A["__init__()"] --> D["Initialize file paths\nor data sources"]
        
        B["__getitem__(index)"] --> E["1. Read data"]
        E --> F["2. Preprocess data"]
        F --> G["3. Return data pair\n(e.g., image and label)"]
        
        C["__len__()"] --> H["Return total size\nof the dataset"]
    end
```

**Implementation Tips:**
1. In `__init__()`, store file paths or preload data into memory
2. In `__getitem__(index)`, implement logic to load and preprocess a single sample
3. In `__len__()`, return the total number of samples in the dataset

Sources: [tutorials/01-basics/pytorch_basics/main.py:137-150]()

## Best Practices for Efficient Data Loading

- Use `num_workers > 0` in DataLoader to enable multi-process data loading
- Use `pin_memory=True` when using GPU to speed up CPU to GPU data transfer
- Apply transformations in the Dataset instead of performing them in training loop
- Use appropriate batch sizes based on available memory
- Enable `shuffle=True` during training to improve model generalization

Sources: [tutorials/01-basics/pytorch_basics/main.py:116-119]()

---

# Page: Logistic Regression

# Logistic Regression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorials/01-basics/logistic_regression/main.py](tutorials/01-basics/logistic_regression/main.py)

</details>



## Purpose and Scope

This document describes the implementation of a logistic regression model using PyTorch for classifying handwritten digits from the MNIST dataset. Logistic regression represents a fundamental classification algorithm that serves as an important step between basic tensor operations and more complex neural network architectures. This tutorial demonstrates how to build, train, and evaluate a multi-class classifier using a simple linear model.

For information about tensor operations and automatic differentiation which underpin this implementation, see [Tensors and Autograd](#2.1). For data loading concepts, see [Data Loading and Preprocessing](#2.2).

Sources: [tutorials/01-basics/logistic_regression/main.py:1-3]()

## MNIST Dataset and Data Preparation

The implementation uses the MNIST dataset consisting of 28×28 pixel grayscale images of handwritten digits (0-9). PyTorch's torchvision package handles the dataset loading and preprocessing:

```mermaid
graph TD
    A["MNIST_Dataset"] --> B["train_dataset (60,000 images)"]
    A --> C["test_dataset (10,000 images)"]
    B --> D["train_loader (batch_size=100)"]
    C --> E["test_loader (batch_size=100)"]
```

The dataset is configured with the following parameters:
- Training set: 60,000 images with labels
- Test set: 10,000 images with labels 
- Images are converted to PyTorch tensors using `transforms.ToTensor()`
- Batch size: 100 images
- Training data is shuffled while test data maintains order

Sources: [tutorials/01-basics/logistic_regression/main.py:14-31]()

## Model Architecture

The logistic regression model in this tutorial consists of a single linear layer that maps the flattened input images directly to class scores. The architecture is intentionally simple:

```mermaid
graph LR
    A["Input_Image (28×28)"] --> B["Flatten (784)"]
    B --> C["nn_Linear (784→10)"]
    C --> D["Softmax (implicit in loss)"]
    D --> E["Output_Probabilities (10 classes)"]
```

Key model characteristics:
- Input size: 784 features (28×28 flattened pixel values)
- Output size: 10 (one score for each digit class)
- Implementation: `nn.Linear(input_size, num_classes)`
- No explicit activation function (handled by loss function)

Sources: [tutorials/01-basics/logistic_regression/main.py:8-9](), [tutorials/01-basics/logistic_regression/main.py:34]()

## Loss Function and Optimizer

The tutorial employs the following components for model training:

```mermaid
flowchart TD
    A["model = nn.Linear(input_size, num_classes)"] --> B["criterion = nn.CrossEntropyLoss()"]
    B --> C["optimizer = torch.optim.SGD(model.parameters(), lr=learning_rate)"]
```

- **Loss function**: `nn.CrossEntropyLoss()` - combines softmax activation and negative log-likelihood loss
- **Optimizer**: `torch.optim.SGD` with learning rate 0.001
- The CrossEntropyLoss internally applies softmax, eliminating the need for a separate activation function in the model definition

Sources: [tutorials/01-basics/logistic_regression/main.py:37-39]()

## Training Process

The training workflow follows a standard supervised learning pattern:

```mermaid
flowchart TD
    A["Training_Loop (num_epochs=5)"] --> B["Batch_Processing"]
    B --> C["images_reshape(-1, input_size)"]
    C --> D["outputs = model(images)"]
    D --> E["loss = criterion(outputs, labels)"]
    E --> F["optimizer.zero_grad()"]
    F --> G["loss.backward()"]
    G --> H["optimizer.step()"]
    H --> B
    A --> I["Model_Evaluation"]
    I --> J["Model_Saving (model.ckpt)"]
```

The training procedure consists of these steps:
1. For each epoch (5 total):
   - Process each batch from the training data loader
   - Reshape images from [batch_size, 1, 28, 28] to [batch_size, 784]
   - Perform forward pass through the model
   - Calculate loss using outputs and true labels
   - Zero gradients from previous step
   - Perform backward pass to compute gradients
   - Update model parameters using the optimizer
   - Print progress every 100 steps

Sources: [tutorials/01-basics/logistic_regression/main.py:42-59]()

## Evaluation Process

After training, the model is evaluated on the test dataset to measure its performance on unseen data:

```mermaid
flowchart LR
    A["Test_Dataset"] --> B["torch.no_grad() context"]
    B --> C["Process_Test_Batches"]
    C --> D["images_reshape(-1, input_size)"]
    D --> E["outputs = model(images)"]
    E --> F["predicted = torch.max(outputs.data, 1)"]
    F --> G["Calculate_Accuracy"]
```

The evaluation process:
1. Uses `torch.no_grad()` to disable gradient calculations for memory efficiency
2. Processes each batch from the test data loader
3. Reshapes images to match the model's input size
4. Performs forward pass to get predictions
5. Determines the predicted class using `torch.max()`
6. Calculates and displays the overall accuracy

Sources: [tutorials/01-basics/logistic_regression/main.py:62-73]()

## Implementation Details

### Key Hyperparameters

The implementation uses the following hyperparameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| input_size | 784 | Flattened 28×28 MNIST images |
| num_classes | 10 | Digit classes (0-9) |
| num_epochs | 5 | Training iterations over dataset |
| batch_size | 100 | Images per training batch |
| learning_rate | 0.001 | Step size for SGD optimizer |

Sources: [tutorials/01-basics/logistic_regression/main.py:7-12]()

### Data Transformation and Loading

```mermaid
flowchart LR
    A["torchvision_datasets_MNIST"] --> B["transform_ToTensor"]
    B --> C["torch_utils_data_DataLoader"]
    C --> D["batch_size_100"]
    D --> E["shuffle_True/False"]
```

The `transforms.ToTensor()` transformation normalizes pixel values to [0,1] range and converts images to PyTorch tensors. DataLoader provides efficient batching with optional shuffling.

Sources: [tutorials/01-basics/logistic_regression/main.py:14-31]()

### Model Training Implementation

The key training operations follow this sequence:

```mermaid
flowchart TD
    A["for epoch in range(num_epochs)"] --> B["for i, (images, labels) in enumerate(train_loader)"]
    B --> C["images.reshape(-1, input_size)"]
    C --> D["outputs = model(images)"]
    D --> E["loss = criterion(outputs, labels)"]
    E --> F["optimizer.zero_grad()"]
    F --> G["loss.backward()"]
    G --> H["optimizer.step()"]
```

Of particular importance:
- `optimizer.zero_grad()` clears accumulated gradients to prevent interference between batches
- `loss.backward()` computes gradients through backpropagation
- `optimizer.step()` updates model parameters based on computed gradients

Sources: [tutorials/01-basics/logistic_regression/main.py:42-59]()

### Evaluation and Model Saving

After training, the model is evaluated and saved:

```mermaid
flowchart TD
    A["with torch.no_grad()"] --> B["for images, labels in test_loader"]
    B --> C["images.reshape(-1, input_size)"]
    C --> D["outputs = model(images)"]
    D --> E["_, predicted = torch.max(outputs.data, 1)"]
    E --> F["Calculate accuracy: (predicted == labels).sum()"]
    F --> G["torch.save(model.state_dict(), 'model.ckpt')"]
```

The model checkpoint is saved to 'model.ckpt' using PyTorch's saving mechanism, which stores only the model parameters rather than the entire model object.

Sources: [tutorials/01-basics/logistic_regression/main.py:62-76]()

## Summary

This logistic regression implementation demonstrates:
1. Loading and preprocessing the MNIST dataset
2. Creating a simple linear classifier
3. Training using SGD optimization and CrossEntropyLoss
4. Evaluating model performance on test data
5. Saving the trained model for future use

The tutorial provides a foundation for understanding more complex neural network architectures while illustrating the core PyTorch workflow for model development, training, and evaluation. Despite its simplicity, this logistic regression model typically achieves reasonable accuracy on the MNIST dataset (around 90%).

---

# Page: Intermediate Tutorials

# Intermediate Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [tutorials/02-intermediate/recurrent_neural_network/main.py](tutorials/02-intermediate/recurrent_neural_network/main.py)

</details>



## Purpose and Scope

This document provides technical documentation for the intermediate-level tutorials in the PyTorch Tutorials repository. These tutorials cover more advanced neural network architectures that build upon the fundamental concepts presented in the [PyTorch Basics](#2) section. The intermediate tutorials demonstrate implementations of various specialized neural network architectures for computer vision and sequence processing tasks.

The tutorials in this section assume familiarity with PyTorch basics including tensors, automatic differentiation, loss functions, and optimization techniques. 

Sources: [README.md:18-23]()

## Overview of Intermediate Tutorials

The Intermediate Tutorials section includes five key models:

1. Convolutional Neural Network (CNN)
2. Deep Residual Network (ResNet)
3. Recurrent Neural Network (RNN)
4. Bidirectional Recurrent Neural Network (BiRNN)
5. Language Model (RNN-LM)

Each tutorial provides a complete implementation of the respective model architecture with minimal code (typically less than 60 lines for the model definition), making it easier to understand the core concepts.

### Tutorial Architecture Relationships

```mermaid
flowchart LR
    FNN["Feedforward Neural Network"]
    CNN["Convolutional Neural Network"]
    ResNet["Deep Residual Network"]
    RNN["Recurrent Neural Network"]
    BiRNN["Bidirectional RNN"]
    RNNLM["Language Model (RNN-LM)"]
    
    FNN --> CNN
    FNN --> RNN
    CNN --> ResNet
    RNN --> BiRNN
    RNN --> RNNLM
```

This diagram illustrates the conceptual dependencies between the different model architectures. The Feedforward Neural Network from the basics section serves as the foundation for both CNNs and RNNs, which are then extended to more specialized architectures.

Sources: [README.md:18-23]()

## Convolutional Neural Network

The CNN tutorial demonstrates how to implement a convolutional neural network for image classification using the MNIST dataset. 

### CNN Architecture

```mermaid
flowchart LR
    subgraph "CNN Architecture"
        direction TB
        Input["Input Image\n28×28×1"] --> Conv1["Conv Layer 1\n16 filters"]
        Conv1 --> Pool1["MaxPool\n2×2"]
        Pool1 --> Conv2["Conv Layer 2\n32 filters"]
        Conv2 --> Pool2["MaxPool\n2×2"]
        Pool2 --> Flatten["Flatten Layer"]
        Flatten --> FC["Fully Connected\n7×7×32 → 10"]
        FC --> Output["Output\n10 classes"]
    end
```

The CNN implementation consists of convolutional layers followed by max pooling layers, a flatten operation, and finally a fully connected layer for classification.

Sources: [README.md:19]()

## Deep Residual Network

The Deep Residual Network (ResNet) tutorial demonstrates how to implement a deeper network architecture that uses skip connections to address the vanishing gradient problem in deep networks. The tutorial uses the CIFAR-10 dataset for image classification.

### ResNet Architecture

```mermaid
flowchart TD
    subgraph "ResNet Block"
        direction LR
        Input["Input"] --> Conv1["Conv Layer 1"]
        Conv1 --> BN1["Batch Norm"]
        BN1 --> ReLU1["ReLU"]
        ReLU1 --> Conv2["Conv Layer 2"]
        Conv2 --> BN2["Batch Norm"]
        Input -- "Skip Connection" --> Add
        BN2 --> Add["Add"]
        Add --> ReLU2["ReLU"]
        ReLU2 --> Output["Output"]
    end

    subgraph "ResNet Architecture"
        direction TD
        In["Input Image"] --> ConvInit["Initial Conv"]
        ConvInit --> Block1["ResBlock 1"]
        Block1 --> Block2["ResBlock 2"]
        Block2 --> Block3["ResBlock 3"]
        Block3 --> AvgPool["Average Pooling"]
        AvgPool --> FC["Fully Connected"]
        FC --> Out["Output\n10 classes"]
    end
```

The key innovation in ResNet is the residual block that allows gradients to flow through the network more effectively via skip connections, enabling the training of much deeper networks.

Sources: [README.md:20]()

## Recurrent Neural Network

The RNN tutorial implements a recurrent neural network for sequence classification using the MNIST dataset. In this context, each MNIST image is treated as a sequence of rows, with each row considered as a time step.

### RNN Architecture and Implementation

```mermaid
flowchart LR
    subgraph "RNN Architecture"
        direction TD
        Input["Input\nSequence"] --> LSTM["LSTM Layers\n(num_layers=2)"]
        LSTM --> LastHidden["Last Hidden State"]
        LastHidden --> FC["Fully Connected"]
        FC --> Output["Output\n10 classes"]
    end

    subgraph "Code Structure"
        direction TD
        RNNClass["RNN class"] --> InitMethod["__init__()\nDefines LSTM and FC"]
        RNNClass --> ForwardMethod["forward()\nProcesses sequence"]
        ForwardMethod --> InitHidden["Initialize hidden state"]
        ForwardMethod --> PropLSTM["Propagate LSTM"]
        PropLSTM --> DecodeState["Decode last state"]
    end
```

The RNN implementation uses LSTM (Long Short-Term Memory) cells to process sequential data, with the following key components:

1. Input layer that accepts sequences (e.g., rows of pixels)
2. LSTM layer with configurable hidden size and number of layers
3. Fully connected layer that maps the final hidden state to class scores

The model handles the MNIST dataset by reshaping each 28×28 image into a sequence of 28 rows, where each row has 28 features.

Sources: [tutorials/02-intermediate/recurrent_neural_network/main.py:39-58]()

### RNN Training and Evaluation

The RNN model is trained using:
- Cross-entropy loss function
- Adam optimizer
- Batch processing of images reshaped into sequences

```mermaid
flowchart TD
    subgraph "RNN Training Process"
        direction TD
        LoadData["Load MNIST data"] --> Reshape["Reshape images\nto sequences"]
        Reshape --> Forward["Forward pass"]
        Forward --> Loss["Calculate loss"]
        Loss --> Backward["Backward pass"]
        Backward --> Optimize["Update parameters"]
        Optimize --> Repeat["Repeat for epochs"]
    end
```

The implementation reshapes the standard MNIST images (28×28) into sequences of length 28, where each element in the sequence has 28 features. This transformation allows the RNN to process the image as a sequence, demonstrating how RNNs can be applied to structured data that isn't inherently sequential.

Sources: [tutorials/02-intermediate/recurrent_neural_network/main.py:67-85](), [tutorials/02-intermediate/recurrent_neural_network/main.py:87-100]()

## Bidirectional Recurrent Neural Network

The Bidirectional RNN tutorial extends the standard RNN by processing sequences in both forward and backward directions, capturing more context for each element in the sequence.

### Bidirectional RNN Architecture

```mermaid
flowchart TD
    subgraph "Bidirectional RNN"
        direction TD
        Input["Input Sequence"] --> Split["Split Processing"]
        Split --> Forward["Forward LSTM"]
        Split --> Backward["Backward LSTM"]
        Forward --> Concat["Concatenate\nHidden States"]
        Backward --> Concat
        Concat --> FC["Fully Connected"]
        FC --> Output["Output\n10 classes"]
    end
```

The key difference between standard RNN and bidirectional RNN is:
- Standard RNN processes sequences in one direction (typically left-to-right)
- Bidirectional RNN processes sequences in both directions simultaneously
- Hidden states from both directions are concatenated or combined
- This provides each time step with both past and future context

BiRNNs are particularly useful for tasks where context from both directions is important, such as natural language processing.

Sources: [README.md:22]()

## Language Model (RNN-LM)

The RNN Language Model tutorial demonstrates how to build a statistical language model using recurrent neural networks. Unlike the previous RNN examples that use image data, this tutorial works with text data.

### RNN-LM Architecture

```mermaid
flowchart TD
    subgraph "RNN Language Model"
        direction TD
        Input["Input Word\nEmbedding"] --> LSTM["LSTM Layers"]
        LSTM --> Hidden["Hidden State"]
        Hidden --> FC["Fully Connected"]
        FC --> Output["Output\nNext Word Probabilities"]
    end

    subgraph "Training Process"
        direction TD
        Corpus["Text Corpus"] --> Tokenize["Tokenize Text"]
        Tokenize --> Batches["Create Batches"]
        Batches --> InputSeq["Input Sequence\n(words 1..n-1)"]
        Batches --> TargetSeq["Target Sequence\n(words 2..n)"]
        InputSeq --> ForwardPass["Forward Pass"]
        ForwardPass --> Loss["Calculate Loss"]
        TargetSeq --> Loss
        Loss --> Backprop["Backpropagation"]
    end
```

The language model:
1. Takes a sequence of words as input
2. Embeds these words into a continuous vector space
3. Processes them through LSTM layers
4. Outputs probability distributions for the next word in the sequence

This implementation is trained on language data to learn the statistical patterns of language, allowing it to predict the next word given a sequence of previous words.

Sources: [README.md:23]()

## Common Implementation Patterns

Across the intermediate tutorials, several patterns emerge in the PyTorch implementations:

1. **Model Architecture Definition**:
   - Models are defined as classes that inherit from `nn.Module`
   - The `__init__` method defines the network layers
   - The `forward` method specifies the data flow through the network

2. **Data Processing**:
   - Data is loaded using PyTorch's `DataLoader` with appropriate transformations
   - Batch processing is used for efficient training
   - Data is moved to the appropriate device (CPU/GPU)

3. **Training Loop**:
   - Forward pass to compute predictions
   - Loss calculation using appropriate criterion
   - Backward pass to compute gradients
   - Parameter updates using an optimizer
   - Progress tracking and reporting

4. **Evaluation**:
   - Model is set to evaluation mode
   - Forward pass is performed without gradient calculation
   - Predictions are compared with ground truth
   - Accuracy metrics are calculated and reported

Sources: [tutorials/02-intermediate/recurrent_neural_network/main.py:39-58](), [tutorials/02-intermediate/recurrent_neural_network/main.py:67-100]()

## Summary Table of Intermediate Models

| Model Type | Architecture | Dataset | Primary Task | Key Features |
|------------|-------------|---------|--------------|--------------|
| CNN | Conv layers + MaxPool + FC | MNIST | Image Classification | Feature extraction with convolutions |
| ResNet | Residual blocks with skip connections | CIFAR-10 | Image Classification | Deep network with residual connections |
| RNN | LSTM + FC | MNIST as sequences | Sequence Classification | Processing sequential data with memory |
| BiRNN | Bidirectional LSTM + FC | MNIST as sequences | Sequence Classification | Context from both directions |
| RNN-LM | Word Embedding + LSTM + FC | Text corpus | Next Word Prediction | Statistical language modeling |

Sources: [README.md:18-23]()

## Next Steps

After completing the intermediate tutorials, users can proceed to the [Advanced Tutorials](#4) section, which covers more complex architectures and applications such as GANs, VAEs, Neural Style Transfer, and Image Captioning.

---

# Page: Recurrent Neural Networks

# Recurrent Neural Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorials/02-intermediate/recurrent_neural_network/main.py](tutorials/02-intermediate/recurrent_neural_network/main.py)

</details>



This document explains the implementation of Recurrent Neural Networks (RNNs) for sequence processing in PyTorch, specifically focusing on using LSTM (Long Short-Term Memory) networks for MNIST digit classification. While RNNs are typically used for time series, text, or other sequential data, this tutorial demonstrates their capability by treating MNIST images as sequences of rows.

## Introduction to Recurrent Neural Networks

Recurrent Neural Networks are a class of neural networks designed for processing sequential data by maintaining internal memory. Unlike feedforward networks, RNNs have connections that feed back into the network, allowing them to maintain information about previous inputs.

```mermaid
graph LR
    X1["Input x₁"] --> RNN1["RNN Cell"]
    RNN1 --> Y1["Output y₁"]
    RNN1 --> |"Hidden State h₁"| RNN2
    
    X2["Input x₂"] --> RNN2["RNN Cell"]
    RNN2 --> Y2["Output y₂"]
    RNN2 --> |"Hidden State h₂"| RNN3["..."]
    
    X3["Input x₃"] --> RNN3
    RNN3 --> Y3["Output y₃"]
    RNN3 --> |"Hidden State h₃"| RNNX["..."]
```

This implementation uses LSTM (Long Short-Term Memory) cells, which are a specific type of RNN architecture designed to better capture long-term dependencies in sequential data.

Sources: [tutorials/02-intermediate/recurrent_neural_network/main.py:39-58]()

## MNIST as a Sequence Problem

In this tutorial, each MNIST image (28×28 pixels) is treated as a sequence of 28 rows, where each row contains 28 pixels. This transformation allows us to demonstrate RNN processing on image data.

```mermaid
graph TD
    A["MNIST Image (28×28)"] --> B["Reshape"]
    B --> C["Sequence of 28 rows"]
    C --> D["Each row: 28 pixels"]
    D --> E["RNN processes one row at a time"]
    E --> F["Final hidden state used for classification"]
```

The key hyperparameters for this sequence representation are:
- `sequence_length = 28` (number of rows/time steps)
- `input_size = 28` (number of features per time step/row)

Sources: [tutorials/02-intermediate/recurrent_neural_network/main.py:10-13](), [tutorials/02-intermediate/recurrent_neural_network/main.py:71](), [tutorials/02-intermediate/recurrent_neural_network/main.py:93]()

## Dataset Preparation

The MNIST dataset is loaded using PyTorch's torchvision utilities:

```mermaid
graph LR
    A["MNIST Dataset"] --> B["torchvision.datasets.MNIST"]
    B --> C["Train Dataset (60,000 images)"]
    B --> D["Test Dataset (10,000 images)"]
    C --> E["DataLoader with batch_size=100"]
    D --> F["DataLoader with batch_size=100"]
```

Images are automatically normalized through `transforms.ToTensor()`, which converts PIL images to PyTorch tensors and scales pixel values from [0, 255] to [0, 1].

During training and testing, images are reshaped from the original format (batch_size, 1, 28, 28) to (batch_size, sequence_length, input_size) to fit the RNN input requirements.

Sources: [tutorials/02-intermediate/recurrent_neural_network/main.py:20-37](), [tutorials/02-intermediate/recurrent_neural_network/main.py:71](), [tutorials/02-intermediate/recurrent_neural_network/main.py:93]()

## RNN Model Architecture

The RNN model is implemented as a class that inherits from `nn.Module`. It consists of an LSTM layer followed by a fully connected layer for classification.

```mermaid
graph TD
    A["Input (batch_size, seq_length, input_size)"] --> B["LSTM Layer"]
    H0["Initial Hidden State h₀"] --> B
    C0["Initial Cell State c₀"] --> B
    B --> D["LSTM Output (batch_size, seq_length, hidden_size)"]
    D --> E["Extract Last Time Step (batch_size, hidden_size)"]
    E --> F["Fully Connected Layer"]
    F --> G["Output (batch_size, num_classes)"]
```

Key components of the RNN class:
- LSTM layer with configurable input size, hidden size, and number of layers
- Initial hidden and cell states initialized to zeros
- Forward method that processes input sequences and returns classification logits

The model uses these specific parameters:
- `hidden_size = 128`: Dimensions of LSTM's hidden state
- `num_layers = 2`: Number of stacked LSTM layers
- `num_classes = 10`: Output classes (digits 0-9)

Sources: [tutorials/02-intermediate/recurrent_neural_network/main.py:39-58]()

## Training Process

The model is trained using the Adam optimizer with cross-entropy loss over multiple epochs:

```mermaid
graph TD
    A["For each epoch"] --> B["For each batch"]
    B --> C["Reshape images to (batch_size, seq_length, input_size)"]
    C --> D["Forward pass through model"]
    D --> E["Calculate loss"]
    E --> F["Backward pass (backpropagation)"]
    F --> G["Update weights using optimizer"]
    G --> |"Next batch"| B
    B --> |"All batches processed"| H["End of epoch"]
    H --> |"Next epoch"| A
```

Training hyperparameters:
- `batch_size = 100`: Number of samples per gradient update
- `num_epochs = 2`: Number of complete passes through the training dataset
- `learning_rate = 0.01`: Step size for weight updates

Sources: [tutorials/02-intermediate/recurrent_neural_network/main.py:67-85]()

## Model Evaluation

After training, the model is evaluated on the test dataset:

```mermaid
graph TD
    A["Set model to evaluation mode"] --> B["Disable gradient calculation"]
    B --> C["For each test batch"]
    C --> D["Reshape images to (batch_size, seq_length, input_size)"]
    D --> E["Forward pass through model"]
    E --> F["Get predicted class (argmax)"]
    F --> G["Compare with true labels"]
    G --> H["Accumulate correct predictions"]
    C --> |"All batches processed"| I["Calculate accuracy"]
```

The evaluation phase:
1. Sets the model to evaluation mode with `model.eval()`
2. Disables gradient calculation with `torch.no_grad()`
3. Processes each test batch and counts correct predictions
4. Calculates and reports the final accuracy as a percentage

Sources: [tutorials/02-intermediate/recurrent_neural_network/main.py:87-100]()

## Saving the Trained Model

After training and evaluation, the model's state dictionary is saved to disk:

```mermaid
graph LR
    A["Trained Model"] --> B["model.state_dict()"]
    B --> C["torch.save()"]
    C --> D["model.ckpt file"]
```

The model is saved using `torch.save()` to create a checkpoint file that can be loaded later for inference or additional training.

Sources: [tutorials/02-intermediate/recurrent_neural_network/main.py:102-103]()

## Implementation Details

### RNN Class Implementation

The core of this tutorial is the RNN class that implements a many-to-one recurrent neural network using LSTM:

```
class RNN(nn.Module):
    def __init__(self, input_size, hidden_size, num_layers, num_classes):
        super(RNN, self).__init__()
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        self.lstm = nn.LSTM(input_size, hidden_size, num_layers, batch_first=True)
        self.fc = nn.Linear(hidden_size, num_classes)
    
    def forward(self, x):
        # Set initial hidden and cell states 
        h0 = torch.zeros(self.num_layers, x.size(0), self.hidden_size).to(device) 
        c0 = torch.zeros(self.num_layers, x.size(0), self.hidden_size).to(device)
        
        # Forward propagate LSTM
        out, _ = self.lstm(x, (h0, c0))  # out: tensor of shape (batch_size, seq_length, hidden_size)
        
        # Decode the hidden state of the last time step
        out = self.fc(out[:, -1, :])
        return out
```

Key elements:
1. The constructor initializes the LSTM and a fully connected layer
2. The `batch_first=True` parameter configures the LSTM to expect input shape (batch_size, seq_length, input_size)
3. The forward method:
   - Creates initial hidden/cell states as zeros
   - Passes the input sequence through the LSTM
   - Takes only the final time step's hidden state for classification
   - Passes this through the fully connected layer to get class scores

Sources: [tutorials/02-intermediate/recurrent_neural_network/main.py:39-58]()

### Training Loop

```
for epoch in range(num_epochs):
    for i, (images, labels) in enumerate(train_loader):
        images = images.reshape(-1, sequence_length, input_size).to(device)
        labels = labels.to(device)
        
        # Forward pass
        outputs = model(images)
        loss = criterion(outputs, labels)
        
        # Backward and optimize
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
```

The training process follows the standard PyTorch pattern:
1. Iterate through epochs and batches
2. Reshape data and move to the device (CPU/GPU)
3. Forward pass to get predictions
4. Calculate loss
5. Zero gradients, backpropagate, and update parameters

Sources: [tutorials/02-intermediate/recurrent_neural_network/main.py:67-85]()

## Performance Considerations

When working with RNNs, especially LSTM networks, several factors can affect performance:

| Factor | Impact | Consideration |
|--------|--------|---------------|
| Sequence Length | Longer sequences require more memory and computation | In this example, 28 time steps is relatively short |
| Hidden Size | Larger hidden size increases model capacity but requires more memory | 128 units provides a balance for MNIST |
| Number of Layers | More layers can capture more complex patterns | 2 layers is sufficient for this task |
| Batch Size | Affects training stability and speed | 100 is a reasonable choice for MNIST |
| Learning Rate | Affects convergence speed and stability | 0.01 works well with Adam optimizer |

The implementation achieves good accuracy on MNIST despite using an architecture primarily designed for sequential data rather than images.

Sources: [tutorials/02-intermediate/recurrent_neural_network/main.py:10-18]()

---

# Page: Language Modeling

# Language Modeling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorials/02-intermediate/language_model/main.py](tutorials/02-intermediate/language_model/main.py)
- [tutorials/03-advanced/generative_adversarial_network/main.py](tutorials/03-advanced/generative_adversarial_network/main.py)

</details>



## Purpose and Scope

This document explains the implementation of a language model using a Recurrent Neural Network (RNN) with Long Short-Term Memory (LSTM) cells in PyTorch. It covers the entire process from loading and processing text data to training a model and generating new text sequences. Language modeling involves predicting the next word in a sequence given the previous words, which is a fundamental task in natural language processing.

For information about basic Recurrent Neural Networks, see [Recurrent Neural Networks](#3.1).

## Overview of Language Modeling

Language modeling is the task of predicting the probability of a sequence of words. Given a sequence of words, a language model outputs a probability distribution over possible next words. These models are used in applications like speech recognition, machine translation, text generation, and spell correction.

```mermaid
flowchart LR
    A["Input Text"] --> B["Preprocessing"]
    B --> C["Word Embeddings"]
    C --> D["LSTM Network"]
    D --> E["Probability Distribution"]
    E --> F["Next Word Prediction"]
    E --> G["Text Generation"]
```

Sources: [tutorials/02-intermediate/language_model/main.py:30-50]()

## System Architecture

The implementation consists of several components working together to create, train, and use a language model:

```mermaid
flowchart TD
    A["Penn Treebank Dataset"] --> B["Corpus Processing"]
    B --> C["Word-to-ID Mapping"]
    C --> D["Input Sequences"]
    D --> E["RNNLM Model"]
    E --> F["Loss Calculation"]
    F --> G["Backpropagation"]
    G --> H["Parameter Update"]
    E --> I["Text Generation"]
    
    subgraph "Model Architecture"
        E1["Embedding Layer"] --> E2["LSTM Layer"]
        E2 --> E3["Linear Layer"]
    end
    
    E -.-> E1
```

Sources: [tutorials/02-intermediate/language_model/main.py:30-50](), [tutorials/02-intermediate/language_model/main.py:63-87]()

## RNNLM Model Implementation

The core of the system is the RNNLM (Recurrent Neural Network Language Model) class, which implements a language model using an LSTM network.

```mermaid
classDiagram
    class RNNLM {
        +embed: Embedding
        +lstm: LSTM
        +linear: Linear
        +forward(x, h)
    }
    
    class Embedding {
        +vocab_size
        +embed_size
    }
    
    class LSTM {
        +embed_size
        +hidden_size
        +num_layers
    }
    
    class Linear {
        +hidden_size
        +vocab_size
    }
    
    RNNLM -- Embedding
    RNNLM -- LSTM
    RNNLM -- Linear
```

The RNNLM model has three main components:
1. **Embedding layer**: Converts word indices to dense vectors
2. **LSTM layer**: Processes the sequence of embedding vectors, maintaining state across time steps
3. **Linear layer**: Maps the LSTM outputs to vocabulary-sized logits

Sources: [tutorials/02-intermediate/language_model/main.py:30-50]()

## Data Processing Flow

The data processing pipeline transforms raw text into a format suitable for training a language model:

```mermaid
flowchart LR
    A["Raw Text"] --> B["Dictionary Creation"]
    B --> C["Text to Word IDs"]
    C --> D["Batching"]
    D --> E["Sequence Creation"]
    E --> F["Input/Target Pairs"]
    
    subgraph "Data Flow Example"
        G["'The cat sat on the mat'"] --> H["[5, 8, 12, 3, 5, 9]"]
        H --> I["Inputs: [5, 8, 12, 3, 5]"]
        H --> J["Targets: [8, 12, 3, 5, 9]"]
    end
```

Sources: [tutorials/02-intermediate/language_model/main.py:23-27](), [tutorials/02-intermediate/language_model/main.py:68-71]()

## Training Process

The training process follows these steps:

1. Initialize model and optimizer
2. For each epoch:
   - Initialize hidden and cell states
   - Process data in mini-batches with sequence length steps
   - Forward pass through model
   - Calculate loss between predictions and targets
   - Backward pass and gradient clipping
   - Update parameters

```mermaid
sequenceDiagram
    participant D as Data Loader
    participant M as RNNLM Model
    participant L as Loss Function
    participant O as Optimizer
    
    Note over D,O: For each epoch
    D->>M: Provide input sequences
    M->>M: Initialize states
    Note over M: For each batch
    M->>M: Forward pass
    M->>L: Output predictions
    L->>O: Calculate loss
    O->>M: Backpropagate gradients
    O->>M: Clip gradients
    O->>M: Update parameters
    Note over M: After training
    M->>M: Generate text
```

Sources: [tutorials/02-intermediate/language_model/main.py:63-87]()

## Text Generation

After training, the model can generate new text by sampling from its output probability distribution:

```mermaid
flowchart TD
    A["Initialize with Random Word"] --> B["Input to Model"]
    B --> C["Forward Pass"]
    C --> D["Get Output Probabilities"]
    D --> E["Sample Next Word"]
    E --> F["Add to Generated Text"]
    F -->|"Feed as new input"| B
```

The model uses temperature-based sampling to generate diverse and coherent text. Words are sampled according to their predicted probability distribution.

Sources: [tutorials/02-intermediate/language_model/main.py:90-117]()

## Model Configuration Parameters

The implementation uses the following hyperparameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| embed_size | 128 | Dimension of word embeddings |
| hidden_size | 1024 | Number of LSTM hidden units |
| num_layers | 1 | Number of LSTM layers |
| num_epochs | 5 | Number of training epochs |
| batch_size | 20 | Batch size for training |
| seq_length | 30 | Length of input sequences |
| learning_rate | 0.002 | Learning rate for Adam optimizer |
| num_samples | 1000 | Number of words to generate |

Sources: [tutorials/02-intermediate/language_model/main.py:13-21]()

## Implementation Details

### RNNLM Class

The RNNLM class implements the language model with embedding, LSTM, and linear layers:

```mermaid
flowchart TD
    A["Input Word IDs"] --> B["Embedding Layer"]
    B --> C["LSTM Layer"]
    C --> D["Reshape Output"]
    D --> E["Linear Layer"]
    E --> F["Vocabulary Predictions"]
```

Sources: [tutorials/02-intermediate/language_model/main.py:30-50]()

### Training Loop with Truncated Backpropagation

The training loop processes sequences in batches and uses truncated backpropagation through time to handle long sequences efficiently:

```mermaid
flowchart LR
    A["Detach States"] --> B["Forward Pass"]
    B --> C["Calculate Loss"]
    C --> D["Backward Pass"]
    D --> E["Clip Gradients"]
    E --> F["Optimizer Step"]
    F -->|"Next Batch"| A
```

Sources: [tutorials/02-intermediate/language_model/main.py:63-87]()

### Text Generation Process

The text generation process involves:

```mermaid
flowchart TD
    A["Initialize States"] --> B["Select Initial Word"]
    B --> C["Input to Model"]
    C --> D["Get Model Output"]
    D --> E["Convert to Probabilities"]
    E --> F["Sample Next Word ID"]
    F --> G["Convert ID to Word"]
    G --> H["Add to Output Text"]
    H -->|"Use as next input"| C
```

Sources: [tutorials/02-intermediate/language_model/main.py:90-117]()

## Performance Metrics

The language model's performance is evaluated using perplexity, which is the exponentiated average negative log-likelihood. Lower perplexity indicates better model performance.

```mermaid
flowchart LR
    A["Model Predictions"] --> B["Cross Entropy Loss"]
    B --> C["Exponentiate Loss"]
    C --> D["Perplexity Score"]
```

Sources: [tutorials/02-intermediate/language_model/main.py:86-87]()

## Code Organization

The main implementation is organized in a single Python file with the following structure:

1. Imports and configuration
2. Data loading and preprocessing
3. RNNLM model definition
4. Training loop
5. Text generation code

Sources: [tutorials/02-intermediate/language_model/main.py:1-120]()

---

# Page: Deep Residual Networks

# Deep Residual Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorials/02-intermediate/deep_residual_network/main.py](tutorials/02-intermediate/deep_residual_network/main.py)

</details>



## Purpose and Scope

This document explains the implementation of Deep Residual Networks (ResNets) in the PyTorch Tutorials repository. The tutorial demonstrates how to build, train, and evaluate a ResNet model on the CIFAR-10 image classification dataset. The implementation is based on the architecture described in the paper "Deep Residual Learning for Image Recognition" (2015), specifically the design for CIFAR-10 outlined in section 4.2 of that paper.

For simpler neural network architectures, see [Feedforward Neural Network](#2.3). For other computer vision models, see [Convolutional Neural Network](#3.1).

## Background on Residual Networks

Residual Networks (ResNets) were introduced to solve the degradation problem that occurs when training very deep neural networks. As networks get deeper, they become harder to train due to vanishing gradients. ResNets address this issue through the use of "skip connections" or "shortcut connections" that allow gradients to flow through the network more effectively.

### The Residual Block Concept

```mermaid
flowchart LR
    input["Input x"] --> conv1["Conv1"]
    conv1 --> bn1["BatchNorm1"]
    bn1 --> relu1["ReLU"]
    relu1 --> conv2["Conv2"]
    conv2 --> bn2["BatchNorm2"]
    
    input --> skip["Skip Connection"]
    
    bn2 --> add["Addition"]
    skip --> add
    
    add --> relu2["ReLU"]
    relu2 --> output["Output"]
```

The key innovation of ResNets is the residual block, which learns residual functions with reference to the layer input. This allows information to flow directly through the network via skip connections.

Sources: [tutorials/02-intermediate/deep_residual_network/main.py:54-75]()

## CIFAR-10 Dataset

The tutorial uses the CIFAR-10 dataset, which consists of 60,000 32x32 color images across 10 classes (6,000 images per class). The dataset is split into 50,000 training images and 10,000 test images.

### Data Preprocessing and Augmentation

The implementation applies several preprocessing and augmentation techniques to improve model performance:

- Padding images to 40×40 pixels
- Random horizontal flipping
- Random cropping back to 32×32 pixels
- Normalization via ToTensor transform

These techniques help increase the effective size of the training dataset and improve model generalization.

Sources: [tutorials/02-intermediate/deep_residual_network/main.py:22-37]()

## ResNet Architecture Implementation

### Overall Architecture

```mermaid
flowchart TD
    input["Input Image (3×32×32)"] --> conv1["Initial Conv (3×16)"]
    conv1 --> bn["BatchNorm2d"]
    bn --> relu["ReLU"]
    
    relu --> layer1["Layer1 (ResBlocks×2)
    16 channels"]
    
    layer1 --> layer2["Layer2 (ResBlocks×2)
    32 channels
    stride=2"]
    
    layer2 --> layer3["Layer3 (ResBlocks×2)
    64 channels
    stride=2"]
    
    layer3 --> avgpool["AvgPool (8×8)"]
    avgpool --> flatten["Flatten"]
    flatten --> fc["Fully Connected
    64 → 10 classes"]
    
    fc --> output["Output
    (class probabilities)"]
```

The ResNet model implemented in this tutorial follows the architecture specified for CIFAR-10 in the original paper. It consists of:

1. An initial convolutional layer
2. Three layer groups, each containing multiple residual blocks
3. Average pooling and a fully connected layer for classification

Sources: [tutorials/02-intermediate/deep_residual_network/main.py:77-114]()

### Residual Block Implementation

The `ResidualBlock` class implements the basic building block of ResNet. Each block consists of:

- Two 3×3 convolutional layers with batch normalization and ReLU activation
- A skip connection that either directly connects the input to the output (if dimensions match) or applies a downsampling convolution (if dimensions change)
- Element-wise addition of the skip connection and the processed path
- Final ReLU activation

The key property of this block is in the forward method, where the input is added to the result of the convolutional operations: `out += residual`.

Sources: [tutorials/02-intermediate/deep_residual_network/main.py:54-75]()

### Layer Construction

```mermaid
flowchart TD
    subgraph "make_layer function"
        input["Input: block, out_channels, blocks, stride"] --> check["Check if downsample needed"]
        check --> create1["Create first block
        (with potential downsample)"]
        create1 --> loop["Loop to create
        remaining blocks"]
        loop --> sequential["Return as
        nn.Sequential"]
    end
    
    subgraph "Usage in ResNet"
        init["__init__"] --> layer1["self.layer1 = make_layer(block, 16, layers[0])"]
        init --> layer2["self.layer2 = make_layer(block, 32, layers[1], 2)"]
        init --> layer3["self.layer3 = make_layer(block, 64, layers[2], 2)"]
    end
```

The `make_layer` method constructs a sequence of residual blocks with specified parameters. The first block in each layer may contain a downsampling operation if the spatial dimensions or number of channels need to change. Subsequent blocks maintain the same dimensions.

Sources: [tutorials/02-intermediate/deep_residual_network/main.py:91-102]()

## Training Process

### Hyperparameters and Configuration

The tutorial uses the following hyperparameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| num_epochs | 80 | Total training epochs |
| batch_size | 100 | Batch size for training |
| learning_rate | 0.001 | Initial learning rate |
| optimizer | Adam | Optimization algorithm |
| loss function | CrossEntropyLoss | Classification loss |

The model is trained on either CPU or GPU, depending on availability, and uses the Adam optimizer with a decaying learning rate schedule.

Sources: [tutorials/02-intermediate/deep_residual_network/main.py:17-20](), [tutorials/02-intermediate/deep_residual_network/main.py:119-126]()

### Learning Rate Schedule

The implementation uses a step decay learning rate schedule:
- Learning rate is divided by 3 every 20 epochs
- This gradual reduction helps the model converge to a better solution

Sources: [tutorials/02-intermediate/deep_residual_network/main.py:124-152]()

### Training Loop

```mermaid
flowchart LR
    start["Start Training"] --> epoch["For each epoch"]
    epoch --> batch["For each batch"]
    
    batch --> forward["Forward Pass
    model(images)"]
    forward --> loss["Calculate Loss
    criterion(outputs, labels)"]
    loss --> backward["Backward Pass
    loss.backward()"]
    backward --> optimize["Update Weights
    optimizer.step()"]
    
    optimize --> next_batch["Next Batch"]
    next_batch --> check_lr["Check if need 
    to update LR"]
    
    check_lr --> end["End Epoch"]
    end --> next_epoch["Next Epoch"]
    next_epoch --> epoch
```

The training process follows the standard PyTorch training paradigm:
1. Load a batch of images and labels
2. Perform forward pass through the model
3. Calculate loss using CrossEntropyLoss
4. Perform backward pass to calculate gradients
5. Update model parameters using the optimizer
6. Repeat for all batches and epochs
7. Decay learning rate at specified intervals

Sources: [tutorials/02-intermediate/deep_residual_network/main.py:128-152]()

## Evaluation and Results

### Testing Procedure

After training, the model is evaluated on the test set:
1. Model is set to evaluation mode (`model.eval()`)
2. Prediction is done without gradient calculation (`torch.no_grad()`)
3. Test images are processed in batches
4. Accuracy is calculated as the percentage of correctly classified images

Sources: [tutorials/02-intermediate/deep_residual_network/main.py:154-167]()

### Model Persistence

The trained model is saved to a checkpoint file (`resnet.ckpt`) for later use or inference.

Sources: [tutorials/02-intermediate/deep_residual_network/main.py:169-170]()

## Implementation Highlights

### Network Initialization

The tutorial initializes a ResNet with 3 layers, each containing 2 residual blocks:

```python
model = ResNet(ResidualBlock, [2, 2, 2]).to(device)
```

This creates a relatively shallow ResNet with 6 residual blocks (plus the initial convolutional layer and final fully connected layer). The network has approximately:
- Initial Conv + 3 layers × 2 blocks × 2 conv layers = 13 convolutional layers
- A single fully connected layer
- Total model depth: ~14 layers

Sources: [tutorials/02-intermediate/deep_residual_network/main.py:116]()

### Computational Benefits of Skip Connections

```mermaid
flowchart LR
    subgraph "Traditional Network"
        a1["Layer 1"] --> a2["Layer 2"]
        a2 --> a3["Layer 3"]
        a3 --> a4["Layer 4"]
    end
    
    subgraph "ResNet Architecture"
        b1["Layer 1"] --> b2["Layer 2"]
        b2 --> b3["Layer 3"]
        b1 --"Skip Connection"--> b3
        b3 --> b4["Layer 4"]
        b2 --"Skip Connection"--> b4
    end
```

The skip connections in ResNet provide several benefits:
1. Better gradient flow during backpropagation
2. Mitigation of the vanishing gradient problem
3. Faster convergence during training
4. Ability to train much deeper networks effectively

These advantages make ResNets particularly effective for complex image recognition tasks where deeper networks can capture more nuanced features.

Sources: [tutorials/02-intermediate/deep_residual_network/main.py:54-75]()

---

# Page: Advanced Tutorials

# Advanced Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [tutorials/03-advanced/image_captioning/README.md](tutorials/03-advanced/image_captioning/README.md)
- [tutorials/03-advanced/image_captioning/build_vocab.py](tutorials/03-advanced/image_captioning/build_vocab.py)
- [tutorials/03-advanced/image_captioning/sample.py](tutorials/03-advanced/image_captioning/sample.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the advanced deep learning models and techniques implemented in the PyTorch Tutorials repository. These tutorials build upon the fundamental concepts covered in the [PyTorch Basics](#2) and [Intermediate Tutorials](#3) sections, presenting more complex architectures and applications in deep learning.

The advanced tutorials demonstrate sophisticated neural network architectures that represent the cutting edge of deep learning research, implemented in a clear and accessible manner using PyTorch. Each tutorial includes minimal, focused code that implements complex models in less than 30 lines where possible.

Sources: [README.md:24-29]()

## Advanced Models Overview

The repository includes four advanced model implementations, each representing a significant area of deep learning research:

| Model | Purpose | Application |
|-------|---------|-------------|
| Generative Adversarial Networks | Generate new data that resembles training samples | Image generation, data augmentation |
| Variational Auto-Encoder | Learn latent representations and generate new samples | Image generation, dimensionality reduction |
| Neural Style Transfer | Apply artistic style from one image to the content of another | Artistic image creation |
| Image Captioning (CNN-RNN) | Generate natural language descriptions of images | Accessibility, image indexing |

Sources: [README.md:25-29]()

## Generative Adversarial Networks

Generative Adversarial Networks (GANs) consist of two neural networks—a generator and a discriminator—that are trained in an adversarial process.

### GAN Architecture

```mermaid
flowchart LR
    Z["Random Noise z"] --> G["Generator Network"]
    G --> X["Generated Image x'"]
    X --> D["Discriminator Network"]
    R["Real Image x"] --> D
    D --> O["Output: Real (1) or Fake (0)"]
```

In the GAN implementation:
1. The generator creates images from random noise
2. The discriminator tries to distinguish between real and generated images
3. The generator aims to create images that fool the discriminator
4. Both networks improve through this adversarial training process

The repository implements GANs for generating MNIST-like digit images, demonstrating how adversarial training can produce realistic samples.

Sources: [README.md:26]()

## Variational Auto-Encoder

Variational Auto-Encoders (VAEs) learn to encode input data into a compressed latent representation and then decode it back to the original form.

### VAE Architecture

```mermaid
flowchart LR
    I["Input x"] --> E["Encoder Network"]
    E --> M["Mean μ"]
    E --> V["Variance σ²"]
    M & V --> S["Sampling z ~ N(μ,σ²)"]
    S --> D["Decoder Network"]
    D --> O["Output x'"]
```

The VAE implementation consists of:
1. An encoder that maps inputs to parameters of a probability distribution in latent space
2. A sampling operation that draws samples from this distribution
3. A decoder that reconstructs the input from the sampled latent representation
4. A loss function that balances reconstruction quality with the regularization of the latent space

VAEs enable both data generation and learning of useful latent space representations of the data.

Sources: [README.md:27]()

## Neural Style Transfer

Neural Style Transfer applies the artistic style from one image to the content of another using convolutional neural networks.

### Neural Style Transfer Process

```mermaid
flowchart TD
    C["Content Image"] --> CNN["Pre-trained CNN\n(Feature Extractor)"]
    S["Style Image"] --> CNN
    CNN --> CF["Content Features"]
    CNN --> SF["Style Features\n(Gram Matrices)"]
    CF & SF --> L["Loss Computation\n(Content + Style Loss)"]
    L --> G["Gradient-based\nOptimization"]
    G --> O["Output Image"]
    G -->|Update| O
```

The Neural Style Transfer implementation:
1. Uses a pre-trained CNN (typically VGG) to extract features from content and style images
2. Defines content loss as the difference between feature activations of content and output images
3. Defines style loss using Gram matrices of feature maps
4. Optimizes the output image to minimize the combined loss

This technique allows for artistic image creation by transferring the style of famous artworks to any content image.

Sources: [README.md:28]()

## Image Captioning (CNN-RNN)

Image Captioning combines computer vision and natural language processing to generate textual descriptions of images using an encoder-decoder architecture.

### Image Captioning System Architecture

```mermaid
graph TD
    I["Input Image"] --> E["EncoderCNN\n(ResNet-152)"]
    E --> F["Feature Vector"]
    F --> D["DecoderRNN\n(LSTM)"]
    V["Vocabulary"] --> D
    D --> C["Generated Caption"]
    
    subgraph "Preprocessing Components"
        BP["build_vocab.py"] --> V
    end
    
    subgraph "Training Process"
        T["train.py"]
        I --> T
        T --> E
        T --> D
    end
    
    subgraph "Inference Process"
        S["sample.py"]
        I --> S
        S --> E
        S --> D
        S --> C
    end
```

### Training vs. Inference Flow

```mermaid
flowchart LR
    subgraph "Training Phase"
        IT["Input Image"] --> ET["EncoderCNN"]
        ET --> FT["Feature Vector"]
        FT --> DT["DecoderRNN"]
        DT --> PT["Predicted Words"]
        GT["Ground Truth Caption"] --> LT["Loss Calculation"]
        PT --> LT
        LT --> BT["Backpropagation"]
    end

    subgraph "Inference Phase"
        II["Input Image"] --> EI["EncoderCNN"]
        EI --> FI["Feature Vector"]
        FI --> DI["DecoderRNN"]
        DI --> PI["Predicted Word"]
        PI -->|"Feedback Loop"| DI
        DI --> CI["Complete Caption"]
    end
```

### Implementation Details

The Image Captioning system consists of these key components:

1. **Encoder CNN**: A pretrained ResNet-152 model that extracts feature vectors from input images
   - Converts the image into a fixed-size feature vector that serves as the initial input to the decoder

2. **Decoder RNN**: An LSTM network that generates a caption word by word
   - During training: Takes ground truth words as input at each step
   - During inference: Uses previously generated words as input for subsequent steps

3. **Vocabulary**: Built from the training dataset (COCO captions)
   - Special tokens include `<start>`, `<end>`, `<pad>`, and `<unk>`
   - Words with frequency below a threshold are replaced with `<unk>`

4. **Preprocessing Pipeline**:
   - `build_vocab.py`: Creates vocabulary from COCO caption annotations
   - `resize.py`: Standardizes image dimensions for the CNN

5. **Training Process**:
   - Feature vectors extracted from images
   - Teacher forcing used to train the LSTM decoder
   - Loss calculated between predicted and actual words

6. **Inference Process**:
   - Feature vector extracted from input image
   - LSTM decoder generates words sequentially
   - Generation stops when `<end>` token is produced

The training and inference phases differ significantly. During training, the decoder can see the ground truth captions, while during inference, the decoder must use its own previous outputs as inputs for the next step.

Sources: [tutorials/03-advanced/image_captioning/README.md:1-10](), [tutorials/03-advanced/image_captioning/sample.py:25-68](), [tutorials/03-advanced/image_captioning/build_vocab.py:8-27]()

### Usage Example

To use the Image Captioning system:

1. Clone the repository and set up dependencies
2. Download the COCO dataset
3. Preprocess the data:
   ```
   python build_vocab.py
   python resize.py
   ```
4. Train the model:
   ```
   python train.py
   ```
5. Generate captions for new images:
   ```
   python sample.py --image='path/to/image.png'
   ```

Alternatively, you can use the pretrained model provided in the repository.

Sources: [tutorials/03-advanced/image_captioning/README.md:14-59](), [tutorials/03-advanced/image_captioning/sample.py:69-81]()

## Common Implementation Patterns

The advanced tutorials showcase several important PyTorch patterns and techniques:

1. **Transfer Learning**: Using pretrained models (like ResNet-152 in Image Captioning) as feature extractors or starting points

2. **Model Evaluation Mode**: Switching between training and inference behavior
   ```python
   # Training mode (default)
   model.train()
   
   # Evaluation mode (using moving averages for BatchNorm)
   model.eval()
   ```

3. **Device Management**: Moving models and data to appropriate devices
   ```python
   device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
   model = model.to(device)
   data = data.to(device)
   ```

4. **Loading Pretrained Weights**:
   ```python
   model.load_state_dict(torch.load(model_path))
   ```

5. **Custom Sampling Logic**: Implementing specialized generation procedures (like in image captioning)

Sources: [tutorials/03-advanced/image_captioning/sample.py:13-44]()

## Conclusion

The advanced tutorials demonstrate sophisticated deep learning model implementations that push beyond standard neural networks. These tutorials provide a bridge between theoretical understanding and practical implementation of complex architectures.

By working through these examples, users gain experience with:

1. Generative models (GANs and VAEs)
2. Style transfer techniques
3. Multi-modal learning (combining vision and language)
4. Advanced PyTorch implementation patterns

Each tutorial builds upon fundamental and intermediate concepts, demonstrating how these building blocks can be combined to create powerful deep learning applications.

Sources: [README.md:24-29]()

---

# Page: Generative Adversarial Networks

# Generative Adversarial Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorials/02-intermediate/language_model/main.py](tutorials/02-intermediate/language_model/main.py)
- [tutorials/03-advanced/generative_adversarial_network/main.py](tutorials/03-advanced/generative_adversarial_network/main.py)

</details>



## Purpose and Scope

This document provides technical documentation for the Generative Adversarial Network (GAN) implementation in the PyTorch Tutorials repository. It covers the architecture, implementation details, and training process of a basic GAN model designed to generate MNIST-like handwritten digit images. This tutorial demonstrates how to build and train both the generator and discriminator networks in a GAN using PyTorch.

## GAN Overview

Generative Adversarial Networks are a class of deep learning models consisting of two neural networks that compete against each other in a minimax game. The implementation in this tutorial focuses on a simple GAN architecture for generating handwritten digits similar to those in the MNIST dataset.

### GAN Architecture

```mermaid
flowchart LR
    Z["Random Noise (z)"] --> G["Generator (G)"]
    G --> FI["Fake Images"]
    FI --> D["Discriminator (D)"]
    RI["Real Images (MNIST)"] --> D
    D --> OP["Probability\n(Real or Fake)"]
```

Sources: [tutorials/03-advanced/generative_adversarial_network/main.py:46-62]()

### Network Structure Details

```mermaid
flowchart TB
    subgraph "Generator"
        G_in["Input: Latent Vector\n(64 dimensions)"]
        G_h1["Hidden Layer 1\n(256 neurons, ReLU)"]
        G_h2["Hidden Layer 2\n(256 neurons, ReLU)"]
        G_out["Output Layer\n(784 neurons, Tanh)"]
        
        G_in --> G_h1 --> G_h2 --> G_out
    end
    
    subgraph "Discriminator"
        D_in["Input: Image\n(784 dimensions)"]
        D_h1["Hidden Layer 1\n(256 neurons, LeakyReLU)"]
        D_h2["Hidden Layer 2\n(256 neurons, LeakyReLU)"]
        D_out["Output Layer\n(1 neuron, Sigmoid)"]
        
        D_in --> D_h1 --> D_h2 --> D_out
    end
    
    G_out --"Generated Images"--> D_in
```

Sources: [tutorials/03-advanced/generative_adversarial_network/main.py:46-62]()

## Implementation Details

### Hyperparameters

The GAN implementation uses the following key hyperparameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| latent_size | 64 | Dimension of the random noise input vector |
| hidden_size | 256 | Number of neurons in hidden layers of both networks |
| image_size | 784 | Dimension of the flattened MNIST image (28×28) |
| batch_size | 100 | Number of samples processed in each training batch |
| num_epochs | 200 | Total number of training epochs |
| learning_rate | 0.0002 | Learning rate for Adam optimizer |

Sources: [tutorials/03-advanced/generative_adversarial_network/main.py:12-18]()

### Network Definitions

#### Generator

The generator is implemented as a simple feedforward neural network with two hidden layers:

- Input layer: 64 dimensions (latent vector)
- Hidden layer 1: 256 neurons with ReLU activation
- Hidden layer 2: 256 neurons with ReLU activation
- Output layer: 784 neurons (flattened 28×28 image) with Tanh activation

The Tanh activation ensures the output is in the range [-1, 1], matching the normalized image data.

Sources: [tutorials/03-advanced/generative_adversarial_network/main.py:54-61]()

#### Discriminator

The discriminator is also a feedforward neural network:

- Input layer: 784 dimensions (flattened image)
- Hidden layer 1: 256 neurons with LeakyReLU activation (slope 0.2)
- Hidden layer 2: 256 neurons with LeakyReLU activation (slope 0.2)
- Output layer: 1 neuron with Sigmoid activation

The Sigmoid activation produces a probability between 0 and 1 indicating whether the input image is real or generated.

Sources: [tutorials/03-advanced/generative_adversarial_network/main.py:46-52]()

### Data Preprocessing

The MNIST dataset is loaded using PyTorch's `torchvision.datasets.MNIST` class. The images are preprocessed by:

1. Converting to PyTorch tensors
2. Normalizing with mean 0.5 and standard deviation 0.5, resulting in pixel values in the range [-1, 1]

This normalization aligns with the output range of the Generator's Tanh activation function.

Sources: [tutorials/03-advanced/generative_adversarial_network/main.py:29-38]()

## Training Process

### GAN Training Flow

```mermaid
flowchart TD
    start["Start Training"] --> prep["Load MNIST Dataset"]
    prep --> train_loop["For each epoch"]
    
    subgraph "Training Loop"
        train_loop --> batch["For each batch"]
        
        subgraph "Discriminator Training"
            batch --> real_loss["Compute D_loss on real images"]
            real_loss --> fake_img["Generate fake images"]
            fake_img --> fake_loss["Compute D_loss on fake images"]
            fake_loss --> d_total["Total D_loss = real_loss + fake_loss"]
            d_total --> d_update["Update Discriminator"]
        end
        
        subgraph "Generator Training"
            d_update --> gen_noise["Generate new random noise"]
            gen_noise --> g_fake["Create new fake images"]
            g_fake --> g_fool["Compute G_loss (fool Discriminator)"]
            g_fool --> g_update["Update Generator"]
        end
        
        g_update --> next_batch["Next batch"]
        next_batch --"if last batch"--> save["Save generated images"]
        save --> next_epoch["Next epoch"]
    end
    
    next_epoch --"if last epoch"--> fin["Save model checkpoints"]
```

Sources: [tutorials/03-advanced/generative_adversarial_network/main.py:81-147]()

### Training the Discriminator

The discriminator is trained to maximize the probability of correctly classifying real and fake images. For each batch:

1. Real images from MNIST are fed to the discriminator
2. The discriminator computes a probability for each image
3. Binary Cross Entropy (BCE) loss is calculated between the output and the real labels (ones)
4. Random noise is sampled from a normal distribution to generate fake images
5. The fake images are fed to the discriminator
6. BCE loss is calculated between the output and the fake labels (zeros)
7. The total discriminator loss is the sum of the real and fake losses
8. The discriminator weights are updated using Adam optimizer

Sources: [tutorials/03-advanced/generative_adversarial_network/main.py:90-112]()

### Training the Generator

The generator is trained to minimize the probability that the discriminator correctly classifies its outputs as fake. After training the discriminator:

1. New random noise is sampled
2. The generator creates fake images from the noise
3. The fake images are fed to the discriminator
4. BCE loss is calculated between the discriminator's output and real labels (ones)
   - Note: Using real labels forces the generator to create images that the discriminator classifies as real
5. The generator weights are updated using Adam optimizer

The implementation follows the non-saturating GAN loss function as recommended in the original GAN paper.

Sources: [tutorials/03-advanced/generative_adversarial_network/main.py:114-130]()

### Visualizing Results

The training process saves:
- Real MNIST images at the beginning of training for comparison
- Generated images at the end of each epoch to visualize the generator's progress

Images are normalized from [-1, 1] to [0, 1] range using the `denorm` function before saving.

Sources: [tutorials/03-advanced/generative_adversarial_network/main.py:137-144]()

## Model Checkpoints

At the end of training, both the generator and discriminator models are saved as checkpoint files:
- Generator: `G.ckpt`
- Discriminator: `D.ckpt`

These checkpoints can be loaded later for inference or to continue training.

Sources: [tutorials/03-advanced/generative_adversarial_network/main.py:146-148]()

## Loss Function Details

```mermaid
flowchart LR
    subgraph "Discriminator Loss"
        d_real["BCE(D(real), 1)"] --> d_sum("+")
        d_fake["BCE(D(G(z)), 0)"] --> d_sum
        d_sum --> d_loss["D_loss"]
    end
    
    subgraph "Generator Loss"
        g_fake["BCE(D(G(z)), 1)"] --> g_loss["G_loss"]
    end
    
    note["Note: BCE = Binary Cross Entropy"]
```

Sources: [tutorials/03-advanced/generative_adversarial_network/main.py:97-109](), [tutorials/03-advanced/generative_adversarial_network/main.py:125]()

The GAN implementation uses Binary Cross Entropy loss (BCE) for both networks:
- For the discriminator, the goal is to maximize log(D(x)) + log(1-D(G(z)))
- For the generator, rather than minimizing log(1-D(G(z))), it maximizes log(D(G(z))) to prevent gradient saturation during early training

---

# Page: Image Captioning System

# Image Captioning System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorials/03-advanced/image_captioning/README.md](tutorials/03-advanced/image_captioning/README.md)
- [tutorials/03-advanced/image_captioning/build_vocab.py](tutorials/03-advanced/image_captioning/build_vocab.py)
- [tutorials/03-advanced/image_captioning/sample.py](tutorials/03-advanced/image_captioning/sample.py)

</details>



## Purpose and Scope

The Image Captioning System automatically generates natural language descriptions for input images. This document describes the implementation of an encoder-decoder architecture that combines a convolutional neural network (CNN) for image feature extraction with a recurrent neural network (RNN) for caption generation. This system represents one of the advanced applications in the PyTorch Tutorials repository, demonstrating the integration of computer vision and natural language processing techniques.

## System Architecture Overview

The image captioning system follows an encoder-decoder framework where an image is processed by a CNN encoder to extract features, which are then fed to an RNN decoder to generate a textual description.

```mermaid
flowchart LR
    A["Input Image"] --> B["EncoderCNN"]
    B --> C["Feature Vector"]
    C --> D["DecoderRNN"]
    E["Vocabulary"] --> D
    D --> F["Generated Caption"]
```

Sources: [tutorials/03-advanced/image_captioning/README.md:1-4](), [tutorials/03-advanced/image_captioning/sample.py:37-52]()

## Core Components

### EncoderCNN

The encoder consists of a pre-trained ResNet-152 model that extracts high-level features from images.

```mermaid
flowchart TD
    subgraph "EncoderCNN"
        A["resnet (ResNet-152)"] --> B["linear (Linear Layer)"]
        B --> C["bn (BatchNorm)"]
        C --> D["relu (ReLU)"]
    end
    E["image_tensor\n(224x224 RGB)"] --> A
    D --> F["features\n(embed_size dimension)"]
```

Sources: [tutorials/03-advanced/image_captioning/sample.py:37-38](), [tutorials/03-advanced/image_captioning/README.md:2]()

### DecoderRNN

The decoder is an LSTM network that generates captions word by word, conditioned on the image features.

```mermaid
flowchart TD
    subgraph "DecoderRNN"
        A["embed (Embedding)"] --> B["lstm (LSTM)"]
        B --> C["linear (Linear Layer)"]
    end
    D["features\n(from EncoderCNN)"] --> B
    E["captions\n(word indices)"] --> A
    C --> F["outputs\n(vocabulary distribution)"]
```

Sources: [tutorials/03-advanced/image_captioning/sample.py:38-39](), [tutorials/03-advanced/image_captioning/README.md:2]()

### Vocabulary

The `Vocabulary` class manages the mapping between words and indices, facilitating the conversion between textual captions and their numerical representation.

```mermaid
flowchart TD
    subgraph "Vocabulary Class"
        A["word2idx\n(dictionary)"] 
        B["idx2word\n(dictionary)"]
        C["add_word()\nmethod"]
        D["__call__()\nmethod"]
    end
    E["COCO Captions"] --> |"build_vocab()"|A
    E --> |"build_vocab()"|B
    F["Word Token"] --> |"lookup"|D
    D --> G["Word Index"]
    H["Word Index"] --> |"lookup"|B
    B --> I["Word Token"]
```

Sources: [tutorials/03-advanced/image_captioning/build_vocab.py:8-27]()

## Data Preprocessing

### Vocabulary Building

The vocabulary is constructed from the COCO dataset's caption annotations:

1. Captions are tokenized using NLTK
2. Word frequencies are counted
3. Words appearing fewer than a threshold number of times are discarded
4. Special tokens (`<pad>`, `<start>`, `<end>`, `<unk>`) are added

```mermaid
flowchart TD
    A["COCO JSON\nAnnotations"] --> B["Tokenize Captions\n(nltk.tokenize)"]
    B --> C["Count Word\nFrequencies"]
    C --> D["Filter by\nThreshold"]
    D --> E["Create Vocabulary\nObject"]
    E --> F["Add Special\nTokens"]
    F --> G["Add Filtered\nWords"]
    G --> H["Save Vocabulary\n(pickle)"]
```

Sources: [tutorials/03-advanced/image_captioning/build_vocab.py:29-61]()

### Image Preprocessing

Images are processed before being fed to the model:

1. Resized to 224×224 pixels
2. Converted to PyTorch tensors
3. Normalized with ImageNet mean and standard deviation

```mermaid
flowchart LR
    A["Original\nImage"] --> B["Resize\n(224×224)"]
    B --> C["Convert to\nTensor"]
    C --> D["Normalize\n(ImageNet stats)"]
    D --> E["Processed\nImage Tensor"]
```

Sources: [tutorials/03-advanced/image_captioning/sample.py:16-23](), [tutorials/03-advanced/image_captioning/sample.py:26-30]()

## System Operation

### Training Process

During training, the system operates as follows:

1. The CNN encoder extracts feature vectors from images
2. Source sequences start with `<start>` and target sequences end with `<end>`
3. The LSTM decoder is trained to predict the next word given the previous words and image features

```mermaid
flowchart TD
    A["Input\nImage"] --> B["EncoderCNN"]
    B --> C["Feature\nVector"]
    D["Caption\nText"] --> E["Create Source/Target\nSequences"]
    C --> F["DecoderRNN"]
    E --> F
    F --> G["Loss\nCalculation"]
    G --> H["Backpropagation\n& Update"]
```

Sources: [tutorials/03-advanced/image_captioning/README.md:6-7]()

### Inference Process

During inference (caption generation):

1. The encoder extracts features from the input image
2. The decoder generates words one by one:
   - Starting with the `<start>` token
   - Using previously generated words as input for the next step
   - Continuing until `<end>` token is generated or maximum length is reached

```mermaid
flowchart TD
    A["Input\nImage"] --> B["EncoderCNN\n(eval mode)"]
    B --> C["Feature\nVector"]
    C --> D["DecoderRNN.sample()"]
    D --> E["Word\nPrediction"]
    E --> |"Until <end>\nor max length"|D
    E --> F["Complete\nCaption"]
```

Sources: [tutorials/03-advanced/image_captioning/README.md:9-10](), [tutorials/03-advanced/image_captioning/sample.py:50-62]()

## Implementation Details

### EncoderCNN and DecoderRNN Interaction

The data flow between encoder and decoder components is illustrated in this detailed diagram:

```mermaid
sequenceDiagram
    participant I as Input Image
    participant E as EncoderCNN
    participant F as Feature Vector
    participant D as DecoderRNN
    participant V as Vocabulary
    participant C as Caption

    I->>E: image_tensor
    E->>F: feature = encoder(image_tensor)
    F->>D: input to decoder
    D->>D: Initialize with <start> token
    loop For each time step
        D->>D: LSTM cell processing
        D->>V: Convert output to word probabilities
        V->>D: Next word token
    end
    D->>C: sampled_ids (word indices)
    C->>V: Convert indices to words
    V->>C: Complete caption
```

Sources: [tutorials/03-advanced/image_captioning/sample.py:46-62]()

### Training vs. Testing Phase Differences

There are important differences between training and testing:

| Phase    | Encoder Mode                     | Decoder Input Method              | Caption Generation            |
|----------|----------------------------------|-----------------------------------|-------------------------------|
| Training | Training mode (batch statistics) | Teacher forcing (ground truth)    | Parallel processing           |
| Testing  | Eval mode (moving averages)      | Previous output feeding           | Sequential word generation    |

Sources: [tutorials/03-advanced/image_captioning/README.md:6-10]()

## Usage Guidelines

### Setting Up the Environment

```bash
git clone https://github.com/pdollar/coco.git
cd coco/PythonAPI/
make
python setup.py build
python setup.py install
cd ../../
git clone https://github.com/yunjey/pytorch-tutorial.git
cd pytorch-tutorial/tutorials/03-advanced/image_captioning/
```

Sources: [tutorials/03-advanced/image_captioning/README.md:18-27]()

### Downloading and Preprocessing Data

```bash
pip install -r requirements.txt
chmod +x download.sh
./download.sh
python build_vocab.py   
python resize.py
```

Sources: [tutorials/03-advanced/image_captioning/README.md:32-42]()

### Training the Model

```bash
python train.py
```

Sources: [tutorials/03-advanced/image_captioning/README.md:47]()

### Testing the Model

```bash
python sample.py --image='png/example.png'
```

Sources: [tutorials/03-advanced/image_captioning/README.md:53]()

### Command-Line Arguments

The `sample.py` script accepts several parameters:

- `--image`: Path to the input image (required)
- `--encoder_path`: Path to the trained encoder model (default: 'models/encoder-5-3000.pkl')
- `--decoder_path`: Path to the trained decoder model (default: 'models/decoder-5-3000.pkl')
- `--vocab_path`: Path to the vocabulary file (default: 'data/vocab.pkl')
- `--embed_size`: Dimension of word embedding vectors (default: 256)
- `--hidden_size`: Dimension of LSTM hidden states (default: 512)
- `--num_layers`: Number of layers in the LSTM (default: 1)

Sources: [tutorials/03-advanced/image_captioning/sample.py:70-80]()

## Pretrained Resources

For users who don't want to train from scratch, pretrained models are available:

- Pretrained model: Can be downloaded and extracted to `./models/`
- Vocabulary file: Can be downloaded and extracted to `./data/`

Sources: [tutorials/03-advanced/image_captioning/README.md:58-59]()

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [tutorials/04-utils/tensorboard/README.md](tutorials/04-utils/tensorboard/README.md)

</details>



## Introduction

This page provides an overview of utility tools included in the PyTorch Tutorials repository. These utilities are designed to support model development, training visualization, and debugging processes. While the main tutorials focus on implementing various neural network architectures, the utilities section demonstrates how to integrate supportive tools to enhance the development workflow.

Currently, the repository focuses on TensorBoard integration as the primary utility, showing how to visualize the training process of deep learning models built with PyTorch.

For information about specific neural network implementations, see [PyTorch Basics](#2) or [Advanced Tutorials](#4).

Sources: [README.md:31-32]()

## TensorBoard Integration

TensorBoard is a visualization tool originally developed for TensorFlow that provides a suite of visualization features for tracking and understanding neural network training. The PyTorch Tutorials repository demonstrates how to integrate TensorBoard with PyTorch models to visualize various aspects of the training process.

The TensorBoard utility in this repository showcases:

1. Visualization of scalar metrics (loss, accuracy)
2. Visualization of model images
3. Visualization of model parameters through histograms

### TensorBoard-PyTorch Integration Architecture

```mermaid
graph TD
    A["PyTorch Model Training"] --> B["Summary Writer Functions"]
    B --> C["TensorBoard Logs"]
    C --> D["TensorBoard Server"]
    D --> E["Web Browser Visualization"]

    subgraph "PyTorch Code"
        A
        B["scalar_summary, image_summary, histogram_summary"]
    end
    
    subgraph "File System"
        C["./logs directory"]
    end
    
    subgraph "Visualization Tools"
        D
        E
    end
```

Sources: [tutorials/04-utils/tensorboard/README.md:1-5]()

### Data Flow in TensorBoard Integration

```mermaid
flowchart LR
    A["Neural Network Model"] --> B["Forward Pass"]
    B --> C["Loss Calculation"]
    C --> D["Backward Pass"]
    D --> E["Parameter Update"]
    
    C -- "scalar_summary" --> F["Loss Metrics"]
    B -- "image_summary" --> G["Input Images"]
    A -- "histogram_summary" --> H["Model Parameters"]
    D -- "histogram_summary" --> I["Parameter Gradients"]
    
    F --> J["TensorBoard Log Files"]
    G --> J
    H --> J
    I --> J
    
    J --> K["TensorBoard Server"]
    K --> L["Web Visualization"]
```

Sources: [tutorials/04-utils/tensorboard/README.md:3]()

## Implementation Details

The TensorBoard integration is implemented through summary functions that record different types of data during the training process:

| Summary Function | Purpose | Data Type |
|-----------------|---------|-----------|
| `scalar_summary` | Record scalar values (loss, accuracy) | Numerical values |
| `image_summary` | Visualize images (input data, generated outputs) | Image tensors |
| `histogram_summary` | Visualize distribution of values (weights, gradients) | Parameter tensors |

These functions are used to write data to log files that TensorBoard can read and visualize.

### Code Structure

```mermaid
classDiagram
    class MNISTNet {
        +conv1
        +conv2
        +fc1
        +fc2
        +forward()
    }
    
    class TrainingProcess {
        +train_model()
        +test_model()
        +scalar_summary()
        +image_summary()
        +histogram_summary()
    }
    
    class TensorBoardLogger {
        +log_dir
        +create_summary_writer()
        +add_graph()
    }
    
    TrainingProcess --> MNISTNet: uses
    TrainingProcess --> TensorBoardLogger: writes logs
```

Sources: [tutorials/04-utils/tensorboard/README.md:3]()

## Setup and Usage

The TensorBoard utility requires specific setup steps to properly integrate with PyTorch models:

### Dependencies

The TensorBoard integration requires additional dependencies beyond the standard PyTorch installation:

```bash
pip install -r requirements.txt
```

### Training with TensorBoard Logging

To train a model with TensorBoard logging enabled:

```bash
python main.py
```

This executes the training process with TensorBoard summary functions that record training metrics, images, and model parameters.

### Viewing TensorBoard Visualizations

To view the logged data in TensorBoard:

```bash
tensorboard --logdir='./logs' --port=6006
```

Then open `http://localhost:6006/` in a web browser to access the TensorBoard interface.

Sources: [tutorials/04-utils/tensorboard/README.md:9-25]()

## Practical Applications

The TensorBoard utility demonstrates several important capabilities for deep learning practitioners:

### Training Monitoring

Real-time visualization of training metrics helps identify issues such as:
- Overfitting (divergence between training and validation loss)
- Underfitting (high loss values)
- Learning rate issues (plateauing or oscillating loss)

### Model Debugging

Visualizing model parameters through histograms helps detect:
- Vanishing gradients (gradients becoming very small)
- Exploding gradients (gradients becoming very large)
- Dead neurons (inactive parts of the network)

### Documentation and Reporting

TensorBoard visualizations can be saved and shared to document model performance and training process for:
- Research papers
- Project reports
- Team collaboration

Sources: [tutorials/04-utils/tensorboard/README.md:3-5]()

## Conclusion

The Utilities section of the PyTorch Tutorials repository currently focuses on TensorBoard integration as a key tool for enhancing the model development workflow. By providing visualization capabilities for training metrics, input data, and model parameters, TensorBoard helps developers better understand, debug, and optimize their PyTorch models.

The implementation shown in the repository demonstrates a practical approach to integrating TensorBoard with PyTorch, offering a template that can be adapted for various deep learning projects.

---

# Page: TensorBoard Integration

# TensorBoard Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorials/04-utils/tensorboard/README.md](tutorials/04-utils/tensorboard/README.md)

</details>



## Purpose and Scope

This document details the integration of TensorBoard with PyTorch in the tutorial repository, explaining how to visualize and monitor neural network training processes. TensorBoard provides powerful visualization capabilities for tracking metrics, parameter distributions, and input data throughout model training. For general information about the repository utilities, see [Utilities](#5).

Sources: tutorials/04-utils/tensorboard/README.md

## TensorBoard Architecture and Integration

TensorBoard integration connects the PyTorch training process with visualization tools through a set of summary functions that capture and log training data.

### Integration Overview

```mermaid
flowchart TD
    A["PyTorch Model Training"] --> B["Summary Functions"]
    B --> C["SummaryWriter"]
    C --> D["Log Files (./logs)"]
    D --> E["TensorBoard Server"]
    E --> F["Browser Visualization"]

    subgraph "PyTorch Code"
        A
        B
    end

    subgraph "TensorBoard Infrastructure"
        C
        D
        E
        F
    end
```

The integration uses three primary summary functions to capture different types of training information:

1. `scalar_summary`: Logs scalar values like loss and accuracy
2. `histogram_summary`: Logs distributions of weights and gradients
3. `image_summary`: Logs input images and potentially feature maps

Sources: tutorials/04-utils/tensorboard/README.md

### Summary Functions Implementation

```mermaid
classDiagram
    class SummaryWriter {
        +add_scalar(tag, scalar_value, step)
        +add_histogram(tag, values, step)
        +add_image(tag, img_tensor, step)
    }
    
    class SummaryFunctions {
        +scalar_summary(tag, value, step)
        +histogram_summary(tag, values, step)
        +image_summary(tag, images, step)
    }
    
    SummaryFunctions --> SummaryWriter: uses
```

Each summary function wraps the corresponding method from TensorBoard's `SummaryWriter` API, simplifying integration with PyTorch code.

Sources: tutorials/04-utils/tensorboard/README.md

## MNIST Classifier Example

The repository demonstrates TensorBoard integration through an MNIST classifier example, where various aspects of the training process are logged and visualized.

### Training Data Flow

```mermaid
flowchart TD
    A["MNIST Dataset"] --> B["DataLoader"]
    B --> C["Neural Network Model"]
    C --> D["Forward Pass"]
    D --> E["Loss Calculation"]
    E --> F["Backward Pass"]
    F --> G["Optimizer Step"]
    
    E -.->|"loss.item()"| H["scalar_summary('loss')"]
    G -.->|"accuracy"| I["scalar_summary('accuracy')"]
    G -.->|"model.parameters()"| J["histogram_summary('weights')"]
    F -.->|"parameter gradients"| K["histogram_summary('gradients')"]
    B -.->|"batch images"| L["image_summary('images')"]
    
    H & I & J & K & L --> M["SummaryWriter"]
    M --> N["Log Files"]
```

This diagram illustrates how different types of data are captured at various stages of the training process and logged to TensorBoard.

Sources: tutorials/04-utils/tensorboard/README.md

### Integration Points

The summary functions are called at strategic points in the training loop:

| Training Stage | Logged Data | Function |
|----------------|-------------|----------|
| Data Loading   | Input images | `image_summary()` |
| Loss Calculation | Loss value | `scalar_summary()` |
| After Epoch | Accuracy | `scalar_summary()` |
| After Parameter Update | Model weights | `histogram_summary()` |
| After Backward Pass | Gradients | `histogram_summary()` |

Sources: tutorials/04-utils/tensorboard/README.md

## Usage Guide

### Installation and Setup

Before using TensorBoard with PyTorch, install the required dependencies:

```
$ pip install -r requirements.txt
```

The requirements include PyTorch and TensorBoard (which is part of TensorFlow).

Sources: tutorials/04-utils/tensorboard/README.md

### Training with TensorBoard Logging

To train the MNIST classifier with TensorBoard logging:

```
$ python main.py
```

This command runs the training process and logs metrics, parameters, and images to the `./logs` directory.

Sources: tutorials/04-utils/tensorboard/README.md

### Viewing TensorBoard Visualizations

To view the training visualizations:

```
$ tensorboard --logdir='./logs' --port=6006
```

Then open `http://localhost:6006/` in your web browser to access the TensorBoard interface.

Sources: tutorials/04-utils/tensorboard/README.md

## TensorBoard Dashboard Components

The TensorBoard interface is organized into several tabs, each providing different visualizations:

```mermaid
flowchart LR
    A["TensorBoard Dashboard"] --> B["SCALARS Tab"]
    A --> C["IMAGES Tab"]
    A --> D["DISTRIBUTIONS Tab"]
    A --> E["HISTOGRAMS Tab"]
    
    B -->|"Displays"| F["Loss & Accuracy Trends"]
    C -->|"Displays"| G["MNIST Input Images"]
    D -->|"Displays"| H["Weight Distribution Changes"]
    E -->|"Displays"| I["Parameter Histograms Over Time"]
```

### Scalars Visualization

The SCALARS tab shows line graphs of metrics logged via `scalar_summary`:
- Training loss over iterations
- Classification accuracy over iterations

These graphs help monitor the training progress and identify potential issues like overfitting or convergence problems.

### Images Visualization

The IMAGES tab displays input data logged via `image_summary`:
- Sample MNIST digits from the training set
- Potential feature visualizations (depending on implementation)

This helps verify data correctness and potentially understand feature learning.

### Parameter Distributions

The DISTRIBUTIONS and HISTOGRAMS tabs show data logged via `histogram_summary`:
- Weight distributions across neural network layers
- Gradient magnitudes during training
- Changes in these distributions over time

These visualizations are valuable for diagnosing training issues like vanishing/exploding gradients or weight saturation.

Sources: tutorials/04-utils/tensorboard/README.md

## Integration Benefits

TensorBoard integration provides several benefits for PyTorch model development:

1. **Real-time monitoring**: Track training progress without interrupting the training process
2. **Debugging assistance**: Identify issues in model behavior through distribution visualizations
3. **Training comparison**: Compare multiple training runs with different hyperparameters
4. **Model understanding**: Gain insights into how the model learns through feature visualizations

By providing these visualization capabilities, TensorBoard significantly enhances the model development workflow in PyTorch.

Sources: tutorials/04-utils/tensorboard/README.md

---

# Page: Repository Information

# Repository Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page provides essential information about the PyTorch Tutorial repository, including its licensing, structure, dependencies, and usage guidelines. This repository serves as a learning resource for deep learning researchers and practitioners who want to learn PyTorch through concise, practical examples.

## Repository Overview

The PyTorch Tutorial repository is a collection of tutorials designed to help users learn PyTorch through practical, concise implementations of various deep learning models. Most tutorials implement models in less than 30 lines of code, making them accessible and easy to understand. The repository complements the [official PyTorch tutorials](http://pytorch.org/tutorials/beginner/deep_learning_60min_blitz.html) and provides a structured learning path from basic to advanced deep learning concepts.

Sources: [README.md:3-5]()

## Repository Structure

The repository is organized into a hierarchical structure that categorizes tutorials by complexity level, allowing users to progress systematically from basic concepts to advanced implementations.

```mermaid
graph TD
    subgraph "Repository Structure"
        root["pytorch-tutorial/"]
        tutorials["tutorials/"]
        basics["01-basics/"]
        intermediate["02-intermediate/"]
        advanced["03-advanced/"]
        utils["04-utils/"]
        logo["logo/"]
    end
    
    root --> tutorials
    root --> logo
    
    tutorials --> basics
    tutorials --> intermediate
    tutorials --> advanced
    tutorials --> utils
    
    subgraph "Basic Tutorials"
        basics --> pytorch_basics["pytorch_basics/"]
        basics --> linear_regression["linear_regression/"]
        basics --> logistic_regression["logistic_regression/"]
        basics --> feedforward_nn["feedforward_neural_network/"]
    end
    
    subgraph "Intermediate Tutorials"
        intermediate --> cnn["convolutional_neural_network/"]
        intermediate --> resnet["deep_residual_network/"]
        intermediate --> rnn["recurrent_neural_network/"]
        intermediate --> birnn["bidirectional_recurrent_neural_network/"]
        intermediate --> language_model["language_model/"]
    end
    
    subgraph "Advanced Tutorials"
        advanced --> gan["generative_adversarial_network/"]
        advanced --> vae["variational_autoencoder/"]
        advanced --> nst["neural_style_transfer/"]
        advanced --> image_caption["image_captioning/"]
    end
    
    subgraph "Utilities"
        utils --> tensorboard["tensorboard/"]
    end
```

**Diagram: Repository Structure and Organization**

Each tutorial directory typically contains:
- `main.py`: The primary script implementing the model
- Dataset handling code
- Model definition and training logic
- Utility functions specific to the tutorial

Sources: [README.md:10-32]()

## License Information

The repository is licensed under the MIT License, which allows users to:
- Use the code for commercial and non-commercial purposes
- Modify and distribute the code
- Include the code in other projects

The license requires that the original copyright notice and permission notice be included in all copies or substantial portions of the software.

Sources: [LICENSE:1-21]()

## Getting Started

Users can quickly get started with the tutorials by following these steps:

```mermaid
flowchart LR
    A["Clone Repository"] --> B["Navigate to Tutorial"]
    B --> C["Run Script"]
    
    A -- "git clone https://github.com/yunjey/pytorch-tutorial.git" --> B
    B -- "cd pytorch-tutorial/tutorials/PATH_TO_PROJECT" --> C
    C -- "python main.py" --> D["View Results"]
```

**Diagram: Repository Usage Workflow**

Sources: [README.md:37-42]()

## Dependencies

The repository requires the following dependencies to run the tutorials:

| Dependency | Version |
|------------|---------|
| Python     | 2.7 or 3.5+ |
| PyTorch    | 0.4.0+  |

For specific tutorials, additional libraries may be required depending on the dataset and visualization needs. Common additional dependencies include:
- NumPy for numerical operations
- Matplotlib for plotting
- Torchvision for computer vision utilities
- PIL/Pillow for image processing

Sources: [README.md:46-48]()

## Tutorial Categories and Progression

The repository provides a structured learning path through its categorization of tutorials:

```mermaid
flowchart TD
    start(["Start Learning PyTorch"]) --> basics["Basics"]
    basics --> intermediate["Intermediate"]
    intermediate --> advanced["Advanced"]
    
    subgraph "Basics"
        basics_1["PyTorch Basics"]
        basics_2["Linear Regression"]
        basics_3["Logistic Regression"]
        basics_4["Feedforward Neural Network"]
    end
    
    subgraph "Intermediate"
        int_1["Convolutional Neural Network"]
        int_2["Deep Residual Network"]
        int_3["Recurrent Neural Network"]
        int_4["Bidirectional RNN"]
        int_5["Language Model (RNN-LM)"]
    end
    
    subgraph "Advanced"
        adv_1["Generative Adversarial Networks"]
        adv_2["Variational Auto-Encoder"]
        adv_3["Neural Style Transfer"]
        adv_4["Image Captioning (CNN-RNN)"]
    end
    
    basics --> basics_1
    basics_1 --> basics_2
    basics_2 --> basics_3
    basics_3 --> basics_4
    
    basics_4 --> int_1
    basics_4 --> int_3
    int_1 --> int_2
    int_3 --> int_4
    int_3 --> int_5
    
    int_1 --> adv_3
    int_1 --> adv_4
    int_3 --> adv_4
    int_2 --> advanced
    int_4 --> advanced
    int_5 --> advanced
    
    utils["TensorBoard Utilities"] -.-> basics
    utils -.-> intermediate
    utils -.-> advanced
```

**Diagram: Tutorial Learning Progression**

Sources: [README.md:10-32]()

## Repository Assets

The repository includes a PyTorch logo in the `logo` directory, used in the README file for branding purposes. This asset is displayed at the top of the README to visually identify the project.

Logo path: `logo/pytorch_logo_2018.svg`

Sources: [README.md:1]()

## File Management

The repository uses `.gitignore` to exclude certain files from version control:

| Excluded Pattern | Description |
|------------------|-------------|
| `*.pkl` | Pickle files, often used for saved models or processed data |
| `*.zip` | Compressed archive files |
| `data/` | Directory containing datasets |
| `.ipynb_checkpoints` | Jupyter notebook checkpoint files |

This helps keep the repository clean by excluding large files, datasets, and temporary files that don't need to be version-controlled.

Sources: [.gitignore:1-5]()

## Related Resources

For more detailed information on specific aspects of the repository, please refer to:

- For an overview of the entire repository and its purpose, see [Overview](#1)
- For information about the repository structure, see [Repository Structure](#1.1)
- For details on the recommended learning path, see [Learning Path](#1.2)
- For specific setup instructions and requirements, see [Setup and Requirements](#1.3)

## Contribution and Maintenance

While explicit contribution guidelines are not provided, users interested in contributing should follow standard GitHub workflow practices:

1. Fork the repository
2. Create a feature branch
3. Make changes
4. Submit a pull request

The repository is maintained under the MIT License and provides a foundation for learning PyTorch through concise, practical examples.

Sources: [README.md:3-5](), [LICENSE:1-21]()

---

# Page: Repository Assets

# Repository Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [logo/pytorch_logo.png](logo/pytorch_logo.png)

</details>



This document details the non-code assets included in the PyTorch Tutorials repository. These assets include graphical elements and resources that support the documentation and visual identity of the repository. For information about the repository structure and organization, see [Repository Structure](#1.1).

## PyTorch Logo

The PyTorch Tutorials repository includes the official PyTorch logo, which serves as the primary visual identifier for the project.

### Logo Specifications

The official PyTorch logo is stored in the repository as a PNG image file with the following specifications:

| Attribute | Value |
|-----------|-------|
| File Path | logo/pytorch_logo.png |
| Format | PNG (Portable Network Graphics) |
| Dimensions | 1024 × 214 pixels |
| Creation Date | January 4, 2017 |
| Modification Date | January 16, 2017 |
| Color Space | sRGB IEC61966-2.1 |
| Software | Adobe Photoshop CC 2015 (Macintosh) |

The logo file contains embedded metadata with color profile information and editing history, indicating professional graphic design work was involved in its creation.

Sources: logo/pytorch_logo.png

## Asset Organization

The repository maintains a simple asset organization structure, with graphical resources separated from code files. This separation helps maintain clarity and makes it easier to locate and update assets when needed.

### Asset Directory Structure

```mermaid
graph TD
    A["PyTorch Tutorials Repository"] --> B["logo/"]
    A --> C["Tutorial Directories"]
    B --> D["pytorch_logo.png"]
    C --> E["01-Basics"]
    C --> F["02-Intermediate"]
    C --> G["03-Advanced"]
    C --> H["04-Utils"]

    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
```

The logo file is stored in a dedicated directory, keeping graphical assets separate from code and tutorial content. This follows standard practices for repository organization, making assets easy to locate and manage.

Sources: logo/pytorch_logo.png

## Asset Integration in Repository

The PyTorch logo serves multiple purposes within the repository ecosystem. Understanding how assets integrate with the codebase helps in maintaining a consistent visual identity across the project.

### Logo Usage in Repository Context

```mermaid
flowchart TD
    A["pytorch_logo.png"] --> B["README Documentation"]
    A --> C["Tutorial Documentation"]
    A --> D["Website Rendering"]
    A --> E["External References"]
    
    subgraph "Repository Identity"
        B
        C
    end
    
    subgraph "External Representation"
        D
        E
    end
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
```

The logo file serves as a key visual element that connects the code samples with the broader PyTorch ecosystem. It provides visual consistency between the tutorial repository and the main PyTorch documentation.

Sources: logo/pytorch_logo.png

## Logo Usage Guidelines

While the repository itself doesn't contain explicit usage guidelines for the PyTorch logo, it's important to follow standard practices when using the logo in derivative works or documentation:

1. **Maintain proportions** - Don't stretch, distort, or alter the aspect ratio of the logo
2. **Preserve clear space** - Allow adequate padding around the logo
3. **Use unmodified version** - Don't alter colors or apply effects to the logo
4. **Attribution** - When using the logo in third-party materials, provide appropriate attribution to PyTorch
5. **Follow PyTorch branding** - For official usage, refer to PyTorch's branding guidelines

These guidelines help maintain consistency in how the PyTorch logo appears across different contexts and materials.

Sources: logo/pytorch_logo.png

## Asset Management Workflow

The repository assets follow a standard workflow for management and updates. Understanding this process helps contributors maintain consistency when working with visual elements.

### Asset Update Process

```mermaid
sequenceDiagram
    participant D as "Designer"
    participant R as "Repository Maintainer"
    participant G as "GitHub Repository"
    participant U as "Repository Users"
    
    D->>R: "Create/update logo assets"
    R->>R: "Verify asset quality and format"
    R->>G: "Commit asset to logo/ directory"
    G->>U: "Asset available in cloned repositories"
    U->>U: "Asset used in documentation or derivatives"
    
    Note over D,R: "Design Phase"
    Note over R,G: "Integration Phase"
    Note over G,U: "Usage Phase"
```

This workflow illustrates how visual assets like the PyTorch logo are created, reviewed, committed to the repository, and ultimately used by developers working with the tutorials.

Sources: logo/pytorch_logo.png

## Relationship to Tutorial Content

The repository assets, particularly the logo, have a direct relationship with the tutorial content structure. The following diagram illustrates how the logo fits into the overall educational content hierarchy.

```mermaid
graph TD
    A["pytorch_logo.png"] --> B["Visual Identity"]
    B --> C["Tutorial Documentation"]
    
    C --> D["Basics Tutorials"]
    C --> E["Intermediate Tutorials"]
    C --> F["Advanced Tutorials"]
    C --> G["Utility Tutorials"]
    
    D --> D1["PyTorch Basics"]
    D --> D2["Linear Regression"]
    D --> D3["Logistic Regression"]
    
    E --> E1["CNN"]
    E --> E2["RNN"]
    E --> E3["ResNet"]
    
    F --> F1["GAN"]
    F --> F2["VAE"]
    F --> F3["Image Captioning"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style D1 fill:white,stroke:black
    style D2 fill:white,stroke:black
    style D3 fill:white,stroke:black
    style E1 fill:white,stroke:black
    style E2 fill:white,stroke:black
    style E3 fill:white,stroke:black
    style F1 fill:white,stroke:black
    style F2 fill:white,stroke:black
    style F3 fill:white,stroke:black
```

The logo provides consistent branding across all tutorial categories, helping users recognize official PyTorch tutorial content regardless of the complexity level they're working with.

Sources: logo/pytorch_logo.png

## Future Asset Development

While the current repository has limited graphical assets (primarily the logo), future development might include additional resources to enhance the educational experience. Potential assets might include:

1. Tutorial-specific diagrams
2. Model architecture visualizations
3. Custom icons for different tutorial categories
4. Branded slide templates for educational presentations

As the repository evolves, maintaining a consistent approach to visual assets will help ensure a cohesive experience for users.

Sources: logo/pytorch_logo.png