<!-- source: DeepWiki mcp.deepwiki.com · repo rasbt/deeplearning-models · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [pytorch_ipynb/mechanics/custom-data-loader-afad.ipynb](pytorch_ipynb/mechanics/custom-data-loader-afad.ipynb)
- [pytorch_ipynb/rnn/rnn_lstm_packed_imdb-glove.ipynb](pytorch_ipynb/rnn/rnn_lstm_packed_imdb-glove.ipynb)

</details>



This document provides an introduction to the deeplearning-models repository, summarizing its purpose, scope, and organization. The repository contains a comprehensive collection of deep learning model implementations across multiple frameworks: PyTorch, PyTorch Lightning, and TensorFlow.

Sources: [README.md:1-4]()

## Purpose and Scope

The deeplearning-models repository serves as a reference collection of various deep learning architectures and implementations in Jupyter Notebooks. It covers multiple model architectures and frameworks with practical examples for each. The repository focuses on providing:

1. Implementation examples of common neural network architectures
2. Training and evaluation techniques
3. Utilities for data handling and processing
4. Examples demonstrating framework-specific features

The repository is primarily organized by framework first, then by model type, allowing users to easily locate implementations based on their framework of choice.

Sources: [README.md:1-4]()

## Repository Organization

The repository follows a hierarchical organization structure based on frameworks and model types:

```mermaid
graph TD
    A["deeplearning-models"] --> B["pytorch_ipynb/"]
    A --> C["pytorch-lightning_ipynb/"]
    A --> D["tensorflow1_ipynb/"]
    
    B --> E["pytorch_ipynb/basic-ml/"]
    B --> F["pytorch_ipynb/mlp/"]
    B --> G["pytorch_ipynb/cnn/"]
    B --> H["pytorch_ipynb/rnn/"]
    B --> I["pytorch_ipynb/transformer/"]
    B --> J["pytorch_ipynb/gan/"]
    B --> K["pytorch_ipynb/autoencoder/"]
    B --> L["pytorch_ipynb/gnn/"]
    B --> M["pytorch_ipynb/mechanics/"]
    
    C --> N["pytorch-lightning_ipynb/mlp/"]
    C --> O["pytorch-lightning_ipynb/cnn/"]
    C --> P["pytorch-lightning_ipynb/transformer/"]
    C --> Q["pytorch-lightning_ipynb/data-augmentation/"]
    C --> R["pytorch-lightning_ipynb/kfold/"]
    C --> S["pytorch-lightning_ipynb/ordinal/"]
    
    D --> T["tensorflow1_ipynb/basic-ml/"]
    D --> U["tensorflow1_ipynb/mlp/"]
    D --> V["tensorflow1_ipynb/cnn/"]
    D --> W["tensorflow1_ipynb/autoencoder/"]
    D --> X["tensorflow1_ipynb/gan/"]
    D --> Y["tensorflow1_ipynb/mechanics/"]
```

Sources: [README.md:7-402]()

## Implementation Patterns

The repository follows two primary implementation patterns: PyTorch and PyTorch Lightning.

```mermaid
graph LR
    subgraph "PyTorch Implementation"
        A["torch.nn.Module"] --> B["Custom Training Loop"]
        B --> C["Manual Metrics Calculation"]
        B --> D["Manual Device Handling"]
        B --> E["Explicit Optimization Steps"]
    end
    
    subgraph "PyTorch Lightning Implementation"
        F["LightningModule"] --> G["training_step()"]
        F --> H["validation_step()"]
        F --> I["configure_optimizers()"]
        J["pl.Trainer"] --> K["trainer.fit()"]
        J --> L["Automatic Logging"]
        J --> M["Device Management"]
    end
```

### PyTorch Implementation Pattern

PyTorch implementations typically include:

1. Model definition as a class inheriting from `torch.nn.Module`
2. Custom training and evaluation loops
3. Manual device (CPU/GPU) management
4. Explicit metric calculation functions

For example, in the RNN implementation, a custom `compute_binary_accuracy` function handles evaluation metrics:

Sources: [pytorch_ipynb/rnn/rnn_lstm_packed_imdb-glove.ipynb:388-398]()

### PyTorch Lightning Implementation

PyTorch Lightning implementations follow a more structured approach:

1. Models inherit from `LightningModule`
2. Training logic is encapsulated in lifecycle methods (`training_step`, `validation_step`)
3. Device management and distributed training handled automatically
4. Built-in logging and callback systems

This approach reduces boilerplate code and standardizes the training process across different models.

## Model Categories

The repository contains implementations for various model architectures across multiple domains:

### Convolutional Neural Networks (CNNs)

```mermaid
graph TD
    A["CNN Architectures"] --> B["Basic CNNs"]
    A --> C["LeNet-5"]
    A --> D["AlexNet"]
    A --> E["VGG Family"]
    A --> F["ResNet Family"]
    A --> G["MobileNet Family"]
    A --> H["DenseNet"]
    A --> I["Network in Network"]
    
    E --> E1["VGG16"]
    E --> E2["VGG19"]
    
    F --> F1["ResNet-18"]
    F --> F2["ResNet-34"]
    F --> F3["ResNet-50"]
    F --> F4["ResNet-101"]
    F --> F5["ResNet-152"]
    
    G --> G1["MobileNetV2"]
    G --> G2["MobileNetV3-Small"]
    G --> G3["MobileNetV3-Large"]
```

The CNN implementations cover architectures from classic models like LeNet-5 to modern architectures like MobileNetV3, trained on datasets including MNIST, CIFAR-10, and CelebA.

Sources: [README.md:29-133]()

### Recurrent Neural Networks (RNNs)

The repository contains implementations of various RNN architectures for sequence modeling tasks:

- Simple RNNs
- Long Short-Term Memory (LSTM) networks
- Gated Recurrent Units (GRU)
- Bidirectional RNNs

These implementations focus primarily on natural language processing tasks such as sentiment analysis on the IMDB dataset, with examples of both packed sequences to handle variable length inputs and pre-trained word embeddings.

Sources: [pytorch_ipynb/rnn/rnn_lstm_packed_imdb-glove.ipynb:1-639](), [README.md:252-277]()

### Transformer Models

```mermaid
graph TD
    A["Transformer Models"] --> B["DistilBERT"]
    
    B --> C["Feature Extraction"]
    B --> D["Fine-tuning"]
    
    C --> C1["Extract CLS Token"]
    C --> C2["Traditional ML Classifiers"]
    C --> C3["sklearn Integration"]
    
    D --> D1["Full Model Fine-tuning"]
    D --> D2["Last Layers Fine-tuning"]
    D --> D3["Automatic Mixed Precision"]
```

The transformer implementations focus on DistilBERT models used for text classification with two primary approaches:
- Feature extraction: Using the transformer as a feature extractor and applying traditional ML classifiers
- Fine-tuning: Adapting the pre-trained model to specific downstream tasks

Sources: [README.md:137-146]()

### Other Model Types

The repository also includes:

- Generative Adversarial Networks (GANs): Both fully connected and convolutional implementations
- Autoencoders: Including variational and convolutional variants
- Graph Neural Networks (GNNs): Basic implementations with different graph convolution approaches
- Multilayer Perceptrons (MLPs): Basic neural networks with various regularization techniques

## Data Handling and Utilities

The repository provides examples of custom data handling for various datasets:

```mermaid
graph TD
    A["Data Utilities"] --> B["Custom DataLoaders"]
    A --> C["Data Augmentation"]
    A --> D["Dataset Loading"]
    
    B --> B1["Dataset Class Implementation"]
    B --> B2["Data Transformations"]
    B --> B3["Batch Processing"]
    
    C --> C1["AutoAugment"]
    C --> C2["TrivialAugment"]
    
    D --> D1["Image Datasets"]
    D --> D2["Text Datasets"]
    D --> D3["Graph Datasets"]
```

The custom dataset implementation pattern typically follows:

1. Creation of a class inheriting from `torch.utils.data.Dataset`
2. Implementation of `__getitem__` and `__len__` methods
3. Application of transformations for preprocessing
4. Integration with DataLoader for batch processing

For example, the AFAD dataset loader demonstrates this implementation pattern:

Sources: [pytorch_ipynb/mechanics/custom-data-loader-afad.ipynb:434-458]()

## Training Techniques and Optimization

The repository demonstrates various training techniques:

- K-Fold Cross-Validation: For robust model evaluation
- Data Augmentation: Using techniques like AutoAugment
- Regularization methods: Dropout, Batch Normalization
- Learning rate strategies: Cyclical learning rates
- Weight initialization techniques: He initialization for CNNs
- Advanced optimization: Mixed precision training, gradient clipping
- Parallel computing: Multi-GPU training with DataParallel, Pipeline Parallelism

## Implementation Summary

The following table summarizes key model implementations in the repository:

| Model Type | PyTorch Implementation | PyTorch Lightning Implementation |
|------------|------------------------|----------------------------------|
| Basic CNN | `pytorch_ipynb/cnn/cnn-basic.ipynb` | `pytorch-lightning_ipynb/cnn/cnn-basic.ipynb` |
| LeNet-5 | `pytorch_ipynb/cnn/cnn-lenet5-mnist.ipynb` | `pytorch-lightning_ipynb/cnn/cnn-lenet5-mnist.ipynb` |
| AlexNet | `pytorch_ipynb/cnn/cnn-alexnet-cifar10.ipynb` | `pytorch-lightning_ipynb/cnn/cnn-alexnet-cifar10.ipynb` |
| ResNet | `pytorch_ipynb/cnn/cnn-resnet*.ipynb` | - |
| DistilBERT | `pytorch_ipynb/transformer/distilbert-*.ipynb` | `pytorch-lightning_ipynb/transformer/distilbert-*.ipynb` |
| LSTM | `pytorch_ipynb/rnn/rnn_lstm_packed_imdb.ipynb` | - |
| GAN | `pytorch_ipynb/gan/gan.ipynb` | - |
| Autoencoder | `pytorch_ipynb/autoencoder/ae-basic.ipynb` | - |

## Related Wiki Pages

For more detailed information about specific components of the repository, refer to these related wiki pages:

- For detailed repository structure, see [Repository Structure](#1.1)
- For PyTorch-specific implementations, see [PyTorch Models](#2)
- For PyTorch Lightning implementations, see [PyTorch Lightning Models](#3)
- For Transformer implementations, see [Transformer Models](#4)
- For training and evaluation techniques, see [Training and Evaluation](#5)

Sources: [README.md:1-427]()

---

