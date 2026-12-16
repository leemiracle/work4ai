# Page: Overview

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

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [pytorch_ipynb/mechanics/custom-data-loader-afad.ipynb](pytorch_ipynb/mechanics/custom-data-loader-afad.ipynb)
- [pytorch_ipynb/rnn/rnn_lstm_packed_imdb-glove.ipynb](pytorch_ipynb/rnn/rnn_lstm_packed_imdb-glove.ipynb)

</details>



This document provides a comprehensive overview of how the deeplearning-models repository is organized. It explains the top-level directory structure, the framework-based organization, and the model-type categorization scheme that will help you navigate and understand the codebase.

## Repository Overview

The deeplearning-models repository contains implementations of various deep learning architectures and techniques using primarily PyTorch and PyTorch Lightning, with some TensorFlow implementations. The repository serves as a learning resource with practical examples of different model architectures ranging from multilayer perceptrons to complex convolutional neural networks, transformers, and generative models.

Sources: [README.md:2-4]()

## Top-Level Directory Structure

The repository is primarily organized by framework and then by model type. At the top level, you'll find directories corresponding to different deep learning frameworks.

```mermaid
graph TD
    A["deeplearning-models"] --> B["pytorch_ipynb"]
    A --> C["pytorch-lightning_ipynb"]
    A --> D["tensorflow1_ipynb"]
    
    B --> B1["basic-ml"]
    B --> B2["mlp"]
    B --> B3["cnn"]
    B --> B4["rnn"]
    B --> B5["transformer"]
    B --> B6["gan"]
    B --> B7["autoencoder"]
    B --> B8["gnn"]
    B --> B9["mechanics"]
    B --> B10["ordinal"]

    C --> C1["mlp"]
    C --> C2["cnn"]
    C --> C3["transformer"]
    C --> C4["kfold"]
    C --> C5["data-augmentation"]
    C --> C6["ordinal"]
    
    D --> D1["basic-ml"]
    D --> D2["mlp"]
    D --> D3["cnn"]
    D --> D4["gan"]
    D --> D5["autoencoder"]
    D --> D6["mechanics"]
```

The diagram above illustrates the main directory structure, showing:

1. **`pytorch_ipynb/`** - Contains pure PyTorch implementations
2. **`pytorch-lightning_ipynb/`** - Contains PyTorch Lightning implementations
3. **`tensorflow1_ipynb/`** - Contains TensorFlow 1.x implementations

Each of these directories further contains subdirectories organized by model type (e.g., mlp, cnn, rnn, etc.).

Sources: [README.md:7-241]()

## Framework-Based Organization

The repository is primarily divided based on the deep learning framework used for implementation:

```mermaid
graph LR
    subgraph "Implementation Frameworks"
        A["PyTorch"] --- B["PyTorch Lightning"]
        A --- C["TensorFlow 1.x"]
    end
    
    subgraph "Implementation Characteristics"
        A --> D["Manual Training Loops"]
        A --> E["Custom Boilerplate"]
        
        B --> F["Structured Training"]
        B --> G["Automated Logging"]
        B --> H["Built-in Callbacks"]
        
        C --> I["Graph-based Implementation"]
        C --> J["Session Management"]
    end
```

### PyTorch Implementations

The PyTorch implementations (`pytorch_ipynb/`) use standard PyTorch patterns including:
- Manual training and evaluation loops
- Direct handling of device placement (CPU/GPU)
- Custom metric tracking and logging

### PyTorch Lightning Implementations

PyTorch Lightning implementations (`pytorch-lightning_ipynb/`) provide more structured versions of the PyTorch models with:
- `LightningModule` class encapsulating model logic
- The `Trainer` class handling the training process
- Automated device management
- Built-in logging capabilities

### TensorFlow Implementations

TensorFlow implementations (`tensorflow1_ipynb/`) follow TensorFlow 1.x patterns:
- Graph-based model definitions
- Session-based execution
- Custom input pipelines

Many models are implemented in multiple frameworks, allowing you to compare implementation approaches.

Sources: [README.md:18-32](), [README.md:313-412]()

## Model Type Organization

Within each framework directory, the models are organized by architectural type:

```mermaid
graph TD
    subgraph "Model Types"
        A["Traditional ML"] --- A1["Perceptron"]
        A --- A2["Logistic Regression"]
        A --- A3["Softmax Regression"]
        
        B["Multilayer Perceptrons"] --- B1["Basic MLP"]
        B --- B2["MLP with Dropout"]
        B --- B3["MLP with BatchNorm"]
        
        C["Convolutional Neural Networks"] --- C1["Basic CNN"]
        C --- C2["LeNet"]
        C --- C3["AlexNet"]
        C --- C4["VGG Family"]
        C --- C5["ResNet Family"]
        C --- C6["MobileNet Family"]
        C --- C7["DenseNet"]
        
        D["Recurrent Neural Networks"] --- D1["Basic RNN"]
        D --- D2["LSTM"]
        D --- D3["GRU"]
        D --- D4["Bidirectional RNN"]
        
        E["Transformers"] --- E1["DistilBERT"]
        
        F["Generative Models"] --- F1["Autoencoders"]
        F --- F2["VAEs"]
        F --- F3["GANs"]
        
        G["Graph Neural Networks"] --- G1["Basic GNN"]
    end
```

This organization allows for logical navigation through the repository based on the type of model you're interested in studying.

Sources: [README.md:7-249]()

## Implementation Pattern Relationships

The relationship between PyTorch and PyTorch Lightning implementations follows a consistent pattern throughout the repository:

```mermaid
graph TD
    subgraph "PyTorch Implementation"
        A1["PyTorch Model"] --> A2["Custom Training Loop"]
        A2 --> A3["Manual Validation"]
        A2 --> A4["Manual Metrics"]
    end
    
    subgraph "PyTorch Lightning Implementation"
        B1["LightningModule"] --> B2["training_step()"]
        B1 --> B3["validation_step()"]
        B1 --> B4["configure_optimizers()"]
        B5["Trainer"] --> B6["fit()"]
        B5 --> B7["test()"]
    end
    
    A1 -.-> B1
```

The comparable implementations allow you to see how the same model can be structured differently depending on the framework, with PyTorch Lightning providing a more organized approach with less boilerplate code.

Sources: [README.md:332-336]()

## Dataset Structure and Organization

Datasets are typically imported in one of three ways:

1. **Built-in datasets** from torchvision, torchtext, or TensorFlow
2. **Custom dataset classes** extending PyTorch's `Dataset` class
3. **Direct loading** of data files

For custom datasets, the repository follows a pattern of:

```mermaid
graph TD
    A["Custom Dataset Class"] --> B["__init__"]
    A --> C["__getitem__"]
    A --> D["__len__"]
    
    B --> E["Load metadata"]
    B --> F["Set transforms"]
    
    C --> G["Load single item"]
    C --> H["Apply transforms"]
    C --> I["Return item with label"]
    
    J["DataLoader"] --> K["Batching"]
    J --> L["Shuffling"]
    J --> M["Multi-processing"]
    
    A --> J
```

An example of a custom dataset implementation can be found in `AFADDatasetAge` class which loads facial images with age labels.

Sources: [pytorch_ipynb/mechanics/custom-data-loader-afad.ipynb:433-458]()

## File Structure Patterns

Each implementation typically follows a similar file structure:

1. **Imports and setup** - Framework imports and configuration
2. **Dataset preparation** - Loading and preprocessing data
3. **Model definition** - Architecture implementation
4. **Training loop** - Training and evaluation code
5. **Utility functions** - Helper functions for various tasks

For example, in RNN implementations:

```mermaid
graph TD
    A["Notebook File"] --> B["Imports and Configuration"]
    A --> C["Dataset Loading"]
    A --> D["Vocabulary Building"]
    A --> E["Model Definition"]
    A --> F["Training Loop"]
    A --> G["Evaluation Metrics"]
    A --> H["Inference Examples"]
    
    C --> C1["torchtext or custom loader"]
    D --> D1["Word embeddings"]
    E --> E1["Network Architecture"]
    F --> F1["Training Steps"]
    F --> F2["Validation Steps"]
    G --> G1["Accuracy Calculation"]
```

An example of this pattern can be seen in the RNN implementations for sentiment analysis on the IMDB dataset.

Sources: [pytorch_ipynb/rnn/rnn_lstm_packed_imdb-glove.ipynb:60-90](), [pytorch_ipynb/rnn/rnn_lstm_packed_imdb-glove.ipynb:324-347]()

## Cross-Framework Model Comparison

Many models are implemented in multiple frameworks, allowing for comparison:

| Model | PyTorch | PyTorch Lightning | TensorFlow |
|-------|---------|-------------------|------------|
| MLP | ✓ | ✓ | ✓ |
| CNN Basic | ✓ | ✓ | ✓ |
| AlexNet | ✓ | ✓ | - |
| LeNet-5 | ✓ | ✓ | - |
| ResNet | ✓ | - | - |
| GANs | ✓ | - | ✓ |
| CORAL Ordinal | ✓ | ✓ | - |

To find a specific implementation, you can:
1. Look for the model type directory under the desired framework
2. Check the README.md table for the specific model variant and available implementations

Sources: [README.md:18-32](), [README.md:35-132]()

## Navigation Tips

To effectively navigate the repository:

1. **Start with framework choice** - Decide whether you want PyTorch, PyTorch Lightning, or TensorFlow
2. **Select model type** - Navigate to the appropriate subfolder (mlp, cnn, rnn, etc.)
3. **Choose specific implementation** - Select the specific model variant (e.g., ResNet-50, VGG-16)
4. **Examine notebook structure** - Each notebook follows the pattern described above

For example, to find a PyTorch Lightning implementation of a CNN with He initialization:
- Go to `pytorch-lightning_ipynb/cnn/`
- Look for `cnn-he-init.ipynb`

Sources: [README.md:35-249]()

## GitHub Repository Structure

The repository also follows GitHub conventions for organization:

```mermaid
graph TD
    A["Repository Root"] --> B["README.md"]
    A --> C["Code Directories"]
    A --> D[".gitignore"]
    
    B --> B1["Model Tables"]
    B --> B2["Implementation Listings"]
    
    C --> C1["pytorch_ipynb"]
    C --> C2["pytorch-lightning_ipynb"]
    C --> C3["tensorflow1_ipynb"]
    
    D --> D1["Dataset Exclusions"]
    D --> D2["Model File Exclusions"]
```

The `.gitignore` file indicates that model weights, datasets, and other large files are not stored in the repository.

Sources: [.gitignore:1-153]()

## Summary

The deeplearning-models repository is organized following three main principles:

1. **Framework-based separation** - Code is primarily divided by the implementation framework
2. **Model-type categorization** - Within each framework, models are organized by architectural type
3. **Consistent implementation patterns** - Similar models follow consistent implementation patterns

This organization makes it easy to compare implementations across frameworks and find specific model architectures for study or reference.

---

# Page: PyTorch Models

# PyTorch Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [pytorch_ipynb/helper_data.py](pytorch_ipynb/helper_data.py)
- [pytorch_ipynb/helper_evaluate.py](pytorch_ipynb/helper_evaluate.py)
- [pytorch_ipynb/helper_train.py](pytorch_ipynb/helper_train.py)
- [pytorch_ipynb/helper_utils.py](pytorch_ipynb/helper_utils.py)
- [pytorch_ipynb/mechanics/custom-data-loader-afad.ipynb](pytorch_ipynb/mechanics/custom-data-loader-afad.ipynb)
- [pytorch_ipynb/mechanics/model-pipeline-vgg16.ipynb](pytorch_ipynb/mechanics/model-pipeline-vgg16.ipynb)
- [pytorch_ipynb/rnn/rnn_lstm_packed_imdb-glove.ipynb](pytorch_ipynb/rnn/rnn_lstm_packed_imdb-glove.ipynb)

</details>



This page provides an overview of the PyTorch implementations available in the deeplearning-models repository. It covers the various model architectures, helper utilities, and training mechanisms implemented using the PyTorch framework. For PyTorch Lightning implementations, see [PyTorch Lightning Models](#3).

## Repository Structure

The PyTorch implementations in this repository are organized by model architecture types, forming a comprehensive collection of deep learning models ranging from simple traditional machine learning algorithms to advanced neural network architectures.

### Architecture Organization

```mermaid
graph TD
    A["PyTorch Models"] --> B["Traditional ML"]
    A --> C["Multilayer Perceptrons"]
    A --> D["Convolutional Neural Networks"]
    A --> E["Recurrent Neural Networks"]
    A --> F["Transformers"]
    A --> G["GANs"]
    A --> H["Autoencoders"]
    A --> I["Graph Neural Networks"]
    
    D --> D1["Basic CNNs"]
    D --> D2["AlexNet"]
    D --> D3["VGG"]
    D --> D4["ResNet"]
    D --> D5["MobileNet"]
    D --> D6["DenseNet"]
    D --> D7["Network in Network"]
    
    E --> E1["Sentiment Analysis RNNs"]
    E --> E2["Sequence-to-Sequence RNNs"]
    
    G --> G1["Basic GANs"]
    G --> G2["Convolutional GANs"]
    G --> G3["Wasserstein GANs"]
    
    H --> H1["Fully-connected Autoencoders"]
    H --> H2["Convolutional Autoencoders"]
    H --> H3["Variational Autoencoders"]
    H --> H4["Conditional VAEs"]
```

Sources: [README.md:3-241]()

## Model Architectures

### Traditional Machine Learning

The repository includes traditional machine learning models implemented in PyTorch:

- Perceptron
- Logistic Regression
- Softmax Regression (Multinomial Logistic Regression)

These implementations serve as foundational examples for understanding PyTorch's basics before moving to more complex architectures.

Sources: [README.md:7-15]()

### Multilayer Perceptrons

Basic neural network implementations with fully connected layers:

- Basic MLP on MNIST
- MLP with Dropout
- MLP with Batch Normalization
- MLP with backpropagation implemented from scratch

Sources: [README.md:18-25]()

### Convolutional Neural Networks

The repository contains a wide variety of CNN architectures:

| Architecture | Variants | Key Characteristics |
|--------------|----------|---------------------|
| Basic CNN | Standard, He Initialization | Fundamental convolutional layers |
| AlexNet | Standard, Grouped Convolutions | Early successful deep CNN architecture |
| DenseNet | DenseNet-121 | Dense connections between layers |
| Fully Convolutional | All Convolutional Net | Only convolutional layers |
| LeNet | LeNet-5 | Classic CNN architecture |
| MobileNet | v2, v3-small, v3-large | Lightweight architecture for mobile applications |
| Network in Network | Standard | Uses MLPs as convolution layers |
| VGG | VGG-16, VGG-19 | Uniform architecture with 3×3 convolutions |
| ResNet | ResNet-18 through ResNet-152 | Uses residual connections |

Sources: [README.md:29-132]()

### Recurrent Neural Networks

The RNN implementations focus on two main application types:

1. **Sentiment Analysis / Classification**:
   - Simple RNN for IMDB reviews
   - RNN with packed sequences
   - LSTM-based RNNs
   - GRU-based RNNs
   - Bidirectional RNNs
   - RNNs with pre-trained word embeddings (GloVe)

2. **Sequence-to-Sequence Models**:
   - Character-level RNNs for text generation

Sources: [README.md:252-276](), [pytorch_ipynb/rnn/rnn_lstm_packed_imdb-glove.ipynb:19-34]()

### Transformers

The repository includes implementations focusing on DistilBERT:

- DistilBERT as feature extractor with traditional ML classifiers
- DistilBERT fine-tuning approaches
- Multilabel DistilBERT classification

Sources: [README.md:137-145]()

### Generative Adversarial Networks

GAN implementations available in the repository include:

- Fully Connected GAN trained on MNIST
- Convolutional GAN on MNIST
- Convolutional GAN with label smoothing
- Wasserstein GANs
- Deep Convolutional GANs (DCGAN) for cats and dogs images and CelebA faces

Sources: [README.md:229-239]()

### Autoencoders

The autoencoder implementations are divided into several categories:

1. **Fully-connected Autoencoders**:
   - Basic autoencoder on MNIST
   - Autoencoder with scikit-learn classifier

2. **Convolutional Autoencoders**:
   - Autoencoder with transposed convolutions
   - Autoencoder with nearest-neighbor interpolation
   - Autoencoder with Jaccard distance

3. **Variational Autoencoders**:
   - Basic variational autoencoder
   - Convolutional variational autoencoder

4. **Conditional Variational Autoencoders**:
   - With and without labels in reconstruction loss
   - Convolutional conditional VAEs

Sources: [README.md:182-224]()

### Graph Neural Networks

The repository includes basic implementations of Graph Neural Networks:

- Basic GNN with Gaussian filter on MNIST
- GNN with edge prediction
- GNN with spectral graph convolution

Sources: [README.md:242-248]()

## Training Infrastructure

The repository provides a comprehensive infrastructure for training deep learning models, with helper modules for common tasks.

### Training Pipeline Components

```mermaid
graph TD
    A["PyTorch Training Pipeline"] --> B["Data Components"]
    A --> C["Model Components"]
    A --> D["Training Components"]
    A --> E["Evaluation Components"]
    
    B --> B1["Dataset Classes"]
    B --> B2["DataLoader Configuration"]
    B --> B3["Data Transformations"]
    
    C --> C1["Model Architecture"]
    C --> C2["Loss Function"]
    C --> C3["Optimizer"]
    
    D --> D1["train_classifier_simple_v1"]
    D --> D2["train_classifier_simple_v2"]
    D --> D3["Learning Rate Scheduling"]
    
    E --> E1["compute_accuracy"]
    E --> E2["compute_epoch_loss"]
    E --> E3["compute_confusion_matrix"]
```

Sources: [pytorch_ipynb/helper_train.py:1-162](), [pytorch_ipynb/helper_evaluate.py:1-73](), [pytorch_ipynb/helper_data.py:1-149]()

### Helper Utilities

The repository includes several helper modules that facilitate model training and evaluation:

1. **helper_train.py**: Contains training functions for classifiers
   - `train_classifier_simple_v1`: Basic training function with optional validation
   - `train_classifier_simple_v2`: Advanced training with checkpoint saving and scheduling

2. **helper_evaluate.py**: Evaluation utilities
   - `compute_accuracy`: Calculate model accuracy on a dataset
   - `compute_epoch_loss`: Calculate average loss over a dataset
   - `compute_confusion_matrix`: Generate confusion matrix for model evaluation

3. **helper_data.py**: Data loading utilities
   - `get_dataloaders_mnist`: Create DataLoader objects for MNIST
   - `get_dataloaders_cifar10`: Create DataLoader objects for CIFAR-10
   - `UnNormalize`: Utility to reverse normalization transform

4. **helper_utils.py**: General utilities
   - `set_all_seeds`: Set random seeds for reproducible results
   - `set_deterministic`: Configure PyTorch for deterministic behavior

Sources: [pytorch_ipynb/helper_train.py:15-162](), [pytorch_ipynb/helper_evaluate.py:7-73](), [pytorch_ipynb/helper_data.py:9-148](), [pytorch_ipynb/helper_utils.py:7-19]()

### Custom Dataset Implementation

The repository includes examples of creating custom dataset classes that conform to PyTorch's Dataset interface:

```mermaid
graph TD
    A["Custom Dataset Class"] --> B["__init__()"]
    A --> C["__getitem__()"]
    A --> D["__len__()"]
    
    B --> B1["Load dataset metadata"]
    B --> B2["Setup transforms"]
    
    C --> C1["Load single item by index"]
    C --> C2["Apply transformations"]
    C --> C3["Return item and label"]
    
    D --> D1["Return dataset size"]
```

A common implementation pattern is demonstrated in the custom dataset classes:

```python
class CustomDataset(Dataset):
    def __init__(self, data_path, transform=None):
        # Initialize dataset resources
        # Load metadata, mappings, etc.
        self.transform = transform
        
    def __getitem__(self, index):
        # Load sample (e.g., image) and label
        # Apply transformations if specified
        # Return item and label tuple
        
    def __len__(self):
        # Return the total number of samples
```

Sources: [pytorch_ipynb/mechanics/custom-data-loader-afad.ipynb:434-458]()

## Advanced Training Techniques

The repository includes implementations of several advanced training techniques:

### Parallel Computing

- Data Parallelism using `DataParallel` for multi-GPU training
- Pipeline Parallelism for distributing model layers across multiple GPUs

```mermaid
graph TD
    A["PyTorch Parallelism"] --> B["Data Parallelism"]
    A --> C["Pipeline Parallelism"]
    
    B --> B1["DataParallel"]
    B --> B2["Same model replicated on each GPU"]
    B --> B3["Different batches on different GPUs"]
    
    C --> C1["Pipe class"]
    C --> C2["Different model layers on different GPUs"]
    C --> C3["Sequential micro-batches"]
```

Sources: [pytorch_ipynb/mechanics/model-pipeline-vgg16.ipynb:41-49](), [pytorch_ipynb/mechanics/model-pipeline-vgg16.ipynb:817-825]()

### Memory Efficiency Techniques

The repository implements memory optimization strategies:
- Gradient checkpointing for reducing memory consumption
- Pinned memory for faster CPU-to-GPU transfers

### Cross-Validation and Data Augmentation

- K-fold cross-validation implementations
- Data augmentation techniques including AutoAugment and TrivialAugment

### Transfer Learning

- Fine-tuning pre-trained models (e.g., VGG16 pretrained on ImageNet)
- Feature extraction from pretrained models

## Conclusion

The PyTorch Models section of the repository provides a comprehensive collection of model implementations ranging from traditional machine learning algorithms to state-of-the-art deep learning architectures. The repository includes not only the model implementations but also a robust training infrastructure with helper utilities for common tasks.

These implementations serve as excellent reference material for understanding how to build, train, and evaluate various deep learning models using PyTorch. The repository's organization by model architecture type makes it easy to find specific implementations of interest.

Sources: [README.md:1-426]()

---

# Page: CNN Implementations

# CNN Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch_ipynb/cnn/cnn-alexnet-cifar10.ipynb](pytorch_ipynb/cnn/cnn-alexnet-cifar10.ipynb)
- [pytorch_ipynb/cnn/cnn-lenet5-cifar10.ipynb](pytorch_ipynb/cnn/cnn-lenet5-cifar10.ipynb)
- [pytorch_ipynb/cnn/cnn-lenet5-mnist.ipynb](pytorch_ipynb/cnn/cnn-lenet5-mnist.ipynb)
- [pytorch_ipynb/cnn/cnn-lenet5-quickdraw.ipynb](pytorch_ipynb/cnn/cnn-lenet5-quickdraw.ipynb)
- [pytorch_ipynb/cnn/cnn-mobilenet-v2-cifar10.ipynb](pytorch_ipynb/cnn/cnn-mobilenet-v2-cifar10.ipynb)
- [pytorch_ipynb/cnn/cnn-mobilenet-v3-large-cifar10.ipynb](pytorch_ipynb/cnn/cnn-mobilenet-v3-large-cifar10.ipynb)
- [pytorch_ipynb/cnn/cnn-mobilenet-v3-small-cifar10.ipynb](pytorch_ipynb/cnn/cnn-mobilenet-v3-small-cifar10.ipynb)
- [pytorch_ipynb/cnn/cnn-resnet34-quickdraw.ipynb](pytorch_ipynb/cnn/cnn-resnet34-quickdraw.ipynb)
- [pytorch_ipynb/helper_plotting.py](pytorch_ipynb/helper_plotting.py)
- [pytorch_ipynb/images/lenet/lenet-5_1.jpg](pytorch_ipynb/images/lenet/lenet-5_1.jpg)
- [pytorch_ipynb/transfer/transferlearning-vgg16-cifar10-1.ipynb](pytorch_ipynb/transfer/transferlearning-vgg16-cifar10-1.ipynb)

</details>



This page documents the various Convolutional Neural Network (CNN) architectures implemented in the PyTorch section of the deeplearning-models repository. It covers the implementation details of classic architectures like LeNet-5, AlexNet, ResNet, and MobileNet variants, focusing on how they are structured and applied to different datasets.

For PyTorch Lightning implementations of CNNs, see [CNN with PyTorch Lightning](#3.2).

## Architecture Overview

The repository includes implementations of several fundamental CNN architectures, ranging from the pioneering LeNet-5 to more modern designs like MobileNet. Each implementation follows a similar pattern but adapts to the specific requirements of the architecture and target dataset.

```mermaid
graph LR
    A["CNN Architectures"] --> B["LeNet-5"]
    A --> C["AlexNet"]
    A --> D["ResNet-34"]
    A --> E["MobileNet"]
    
    B --> B1["MNIST"]
    B --> B2["CIFAR-10"]
    B --> B3["QuickDraw"]
    
    C --> C1["CIFAR-10"]
    
    D --> D1["QuickDraw"]
    
    E --> E1["MobileNet-v2 (CIFAR-10)"]
    E --> E2["MobileNet-v3-small (CIFAR-10)"]
```

Sources:
- pytorch_ipynb/cnn/cnn-lenet5-mnist.ipynb
- pytorch_ipynb/cnn/cnn-lenet5-cifar10.ipynb
- pytorch_ipynb/cnn/cnn-lenet5-quickdraw.ipynb
- pytorch_ipynb/cnn/cnn-alexnet-cifar10.ipynb
- pytorch_ipynb/cnn/cnn-resnet34-quickdraw.ipynb
- pytorch_ipynb/cnn/cnn-mobilenet-v2-cifar10.ipynb
- pytorch_ipynb/cnn/cnn-mobilenet-v3-small-cifar10.ipynb

## Implementation Pattern

All CNN implementations in the repository follow a consistent structure, making it easy to understand and adapt them for different purposes.

```mermaid
graph TD
    A["CNN Implementation"] --> B["Model Definition"]
    A --> C["Hyperparameters & Settings"]
    A --> D["Dataset Preparation"]
    A --> E["Training Loop"]
    A --> F["Evaluation"]
    
    B --> B1["Network Architecture Class"]
    B --> B2["Forward Method"]
    
    C --> C1["Batch Size, Learning Rate"]
    C --> C2["Epochs, Random Seed"]
    C --> C3["Device Configuration"]
    
    D --> D1["Data Loading"]
    D --> D2["Transformations"]
    D --> D3["Data Augmentation"]
    
    E --> E1["Loss Function"]
    E --> E2["Optimizer"]
    E --> E3["Training Iterations"]
    
    F --> F1["Accuracy Metrics"]
    F --> F2["Confusion Matrix"]
    F --> F3["Visualization"]
```

Sources:
- pytorch_ipynb/cnn/cnn-alexnet-cifar10.ipynb
- pytorch_ipynb/cnn/cnn-lenet5-mnist.ipynb

## LeNet-5 Architecture

LeNet-5, designed by Yann LeCun in 1998, is considered the pioneering CNN architecture. It was originally designed for handwritten digit recognition.

### Architecture Details

The repository implements LeNet-5 with slight modifications from the original architecture, such as using ReLU activations instead of sigmoid and softmax output instead of Euclidean RBF.

```mermaid
graph LR
    A["Input <br> (32x32)"] --> B["C1: Conv <br> (5x5, 6 filters)"]
    B --> C["S2: Max Pool <br> (2x2)"]
    C --> D["C3: Conv <br> (5x5, 16 filters)"]
    D --> E["S4: Max Pool <br> (2x2)"]
    E --> F["F5: Fully <br> Connected (120)"]
    F --> G["F6: Fully <br> Connected (84)"]
    G --> H["Output <br> (10 classes)"]
```

Sources:
- pytorch_ipynb/cnn/cnn-lenet5-mnist.ipynb
- pytorch_ipynb/images/lenet/lenet-5_1.jpg

### Implementation

The LeNet-5 implementation consists of two main components: the feature extraction layers and the classifier layers.

```python
class LeNet5(nn.Module):
    def __init__(self, num_classes, grayscale=False):
        super(LeNet5, self).__init__()
        
        self.grayscale = grayscale
        self.num_classes = num_classes

        if self.grayscale:
            in_channels = 1
        else:
            in_channels = 3

        self.features = nn.Sequential(
            nn.Conv2d(in_channels, 6, kernel_size=5),
            nn.Tanh(),
            nn.MaxPool2d(kernel_size=2),
            nn.Conv2d(6, 16, kernel_size=5),
            nn.Tanh(),
            nn.MaxPool2d(kernel_size=2)
        )

        self.classifier = nn.Sequential(
            nn.Linear(16*5*5, 120),
            nn.Tanh(),
            nn.Linear(120, 84),
            nn.Tanh(),
            nn.Linear(84, num_classes),
        )

    def forward(self, x):
        x = self.features(x)
        x = torch.flatten(x, 1)
        logits = self.classifier(x)
        probas = F.softmax(logits, dim=1)
        return logits, probas
```

Sources:
- [pytorch_ipynb/cnn/cnn-lenet5-mnist.ipynb:303-341]()

The implementation is adapted for different datasets (MNIST, CIFAR-10, QuickDraw) with appropriate adjustments for input dimensions and channels.

## AlexNet Architecture

AlexNet, designed by Alex Krizhevsky in 2012, was a breakthrough architecture that significantly outperformed previous models on the ImageNet competition and popularized CNNs for computer vision.

### Architecture Details

```mermaid
graph TD
    A["Input <br> (224x224)"] --> B["Conv1 <br> (11x11, 64)"]
    B --> C["MaxPool1 <br> (3x3, stride 2)"]
    C --> D["Conv2 <br> (5x5, 192)"]
    D --> E["MaxPool2 <br> (3x3, stride 2)"]
    E --> F["Conv3 <br> (3x3, 384)"]
    F --> G["Conv4 <br> (3x3, 256)"]
    G --> H["Conv5 <br> (3x3, 256)"]
    H --> I["MaxPool3 <br> (3x3, stride 2)"]
    I --> J["FC <br> (4096)"]
    J --> K["FC <br> (4096)"]
    K --> L["Output <br> (1000)"]
```

Sources:
- pytorch_ipynb/cnn/cnn-alexnet-cifar10.ipynb

### Implementation

AlexNet in this repository is adapted for smaller datasets like CIFAR-10 with appropriate modifications:

```python
class AlexNet(nn.Module):
    def __init__(self, num_classes):
        super(AlexNet, self).__init__()
        self.features = nn.Sequential(
            nn.Conv2d(3, 64, kernel_size=11, stride=4, padding=2),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(kernel_size=3, stride=2),
            
            nn.Conv2d(64, 192, kernel_size=5, padding=2),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(kernel_size=3, stride=2),
            
            nn.Conv2d(192, 384, kernel_size=3, padding=1),
            nn.ReLU(inplace=True),
            
            nn.Conv2d(384, 256, kernel_size=3, padding=1),
            nn.ReLU(inplace=True),
            
            nn.Conv2d(256, 256, kernel_size=3, padding=1),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(kernel_size=3, stride=2),
        )
        self.avgpool = nn.AdaptiveAvgPool2d((6, 6))
        self.classifier = nn.Sequential(
            nn.Dropout(0.5),
            nn.Linear(256 * 6 * 6, 4096),
            nn.ReLU(inplace=True),
            nn.Dropout(0.5),
            nn.Linear(4096, 4096),
            nn.ReLU(inplace=True),
            nn.Linear(4096, num_classes)
        )

    def forward(self, x):
        x = self.features(x)
        x = self.avgpool(x)
        x = x.view(x.size(0), 256 * 6 * 6)
        logits = self.classifier(x)
        probas = F.softmax(logits, dim=1)
        return logits
```

Sources:
- [pytorch_ipynb/cnn/cnn-alexnet-cifar10.ipynb:414-454]()

## ResNet Architecture

ResNet (Residual Network), introduced by Kaiming He et al. in 2015, addresses the vanishing gradient problem using skip connections that allow the gradient to flow through the network more easily.

### Architecture Details

The repository implements ResNet-34, which includes multiple residual blocks:

```mermaid
graph TD
    subgraph "ResNet-34 Architecture"
        A["Input"] --> B["7x7 Conv, 64"]
        B --> C["3x3 MaxPool"]
        C --> D["ResBlock (64)"]
        D --> E["ResBlock (64)"]
        E --> F["ResBlock (64)"]
        F --> G["ResBlock (128)"]
        G --> H["ResBlock (128)"]
        H --> I["ResBlock (128)"]
        I --> J["ResBlock (128)"]
        J --> K["ResBlock (256)"]
        K --> L["ResBlock (256)"]
        L --> M["ResBlock (256)"]
        M --> N["ResBlock (256)"]
        N --> O["ResBlock (256)"]
        O --> P["ResBlock (256)"]
        P --> Q["ResBlock (512)"]
        Q --> R["ResBlock (512)"]
        R --> S["ResBlock (512)"]
        S --> T["Global AvgPool"]
        T --> U["FC, Output"]
    end

    subgraph "Residual Block"
        V["Input"] --> W["3x3 Conv"]
        W --> X["BatchNorm"]
        X --> Y["ReLU"]
        Y --> Z["3x3 Conv"]
        Z --> AA["BatchNorm"]
        V --> AA
        AA --> AB["ReLU"]
    end
```

Sources:
- pytorch_ipynb/cnn/cnn-resnet34-quickdraw.ipynb

The key innovation in ResNet is the skip connection that adds the input of a block directly to its output, allowing gradients to flow more easily during backpropagation.

## MobileNet Architecture

MobileNet is designed for efficient deployment on mobile and embedded devices, using depthwise separable convolutions to reduce model size and computational requirements.

### MobileNet Variants

The repository implements:

1. MobileNet-v2 - Introduces inverted residuals and linear bottlenecks
2. MobileNet-v3-small - Further optimized version with squeeze-and-excitation blocks and architecture search

```mermaid
graph TD
    subgraph "MobileNet-v2 Block"
        A["Input"] --> B["1x1 Conv <br> (Expansion)"]
        B --> C["3x3 DWConv <br> (Depthwise)"]
        C --> D["1x1 Conv <br> (Projection)"]
        A --> D
    end
    
    subgraph "MobileNet-v3 Block"
        E["Input"] --> F["1x1 Conv <br> (Expansion)"]
        F --> G["3x3 DWConv <br> (Depthwise)"]
        G --> H["SE Block <br> (Squeeze-Excitation)"]
        H --> I["1x1 Conv <br> (Projection)"]
        E --> I
    end
```

Sources:
- pytorch_ipynb/cnn/cnn-mobilenet-v2-cifar10.ipynb
- pytorch_ipynb/cnn/cnn-mobilenet-v3-small-cifar10.ipynb

## Training and Evaluation Process

The training process for all CNN models follows a consistent pattern:

```mermaid
graph TD
    A["Initialize Model"] --> B["Define Optimizer"]
    B --> C["Training Loop"]
    C --> C1["Forward Pass"]
    C1 --> C2["Calculate Loss"]
    C2 --> C3["Backpropagate"]
    C3 --> C4["Update Parameters"]
    C --> D["Evaluate on Validation Set"]
    D --> E["Save Best Model"]
    E --> F["Test on Test Set"]
```

Sources:
- pytorch_ipynb/cnn/cnn-alexnet-cifar10.ipynb
- pytorch_ipynb/cnn/cnn-lenet5-mnist.ipynb

### Common Training Code Pattern

The training process typically uses a helper function called `train_classifier_simple_v1` or `train_classifier_simple_v2` that encapsulates the training loop logic:

```python
# Typical training loop pattern
model = SomeNetwork(NUM_CLASSES)
model.to(DEVICE)
optimizer = torch.optim.Adam(model.parameters(), lr=LEARNING_RATE)

log_dict = train_classifier_simple_v1(
    num_epochs=NUM_EPOCHS, 
    model=model, 
    optimizer=optimizer, 
    device=DEVICE, 
    train_loader=train_loader, 
    valid_loader=valid_loader, 
    logging_interval=50
)
```

Sources:
- [pytorch_ipynb/cnn/cnn-alexnet-cifar10.ipynb:807-810]()

## Utility Functions

The repository provides several utility functions to support CNN implementations:

### Data Loading

The `get_dataloaders_cifar10` function (and similar functions for other datasets) handles data preparation, augmentation, and loading:

```python
train_loader, valid_loader, test_loader = get_dataloaders_cifar10(
    batch_size=BATCH_SIZE, 
    validation_fraction=0.1,
    train_transforms=train_transforms,
    test_transforms=test_transforms,
    num_workers=2
)
```

Sources:
- [pytorch_ipynb/cnn/cnn-mobilenet-v2-cifar10.ipynb:153-158]()

### Evaluation

Functions like `compute_accuracy` and `compute_confusion_matrix` are used for model evaluation:

```python
def compute_accuracy(model, data_loader, device):
    correct_pred, num_examples = 0, 0
    for features, targets in data_loader:
        features = features.to(device)
        targets = targets.to(device)
        logits, probas = model(features)
        _, predicted_labels = torch.max(probas, 1)
        num_examples += targets.size(0)
        correct_pred += (predicted_labels == targets).sum()
    return correct_pred.float()/num_examples * 100
```

Sources:
- [pytorch_ipynb/cnn/cnn-lenet5-mnist.ipynb:534-545]()

### Visualization

Helper functions like `plot_training_loss`, `plot_accuracy`, and `plot_confusion_matrix` provide visualization capabilities for training metrics and model performance:

```python
# Common visualization pattern
plot_training_loss(log_dict['train_loss'], NUM_EPOCHS, len(train_loader))
plot_accuracy(log_dict['train_acc'], log_dict['valid_acc'])
```

Sources:
- pytorch_ipynb/helper_plotting.py

## Summary

The CNN implementations in this repository showcase a range of architectures from classic designs like LeNet-5 and AlexNet to more modern variants like ResNet and MobileNet. Each implementation follows a consistent pattern with model definition, training, and evaluation components.

Key features of the implementations include:
1. Clean, modular architecture definitions
2. Consistent training and evaluation processes
3. Support for various datasets (MNIST, CIFAR-10, QuickDraw)
4. Comprehensive utilities for visualization and analysis

These implementations serve as excellent examples for understanding CNN architectures and their practical application to image classification tasks.

---

# Page: GAN Implementations

# GAN Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch_ipynb/gan/dc-wgan-1.ipynb](pytorch_ipynb/gan/dc-wgan-1.ipynb)
- [pytorch_ipynb/gan/gan-conv-smoothing.ipynb](pytorch_ipynb/gan/gan-conv-smoothing.ipynb)
- [pytorch_ipynb/gan/gan-conv.ipynb](pytorch_ipynb/gan/gan-conv.ipynb)
- [pytorch_ipynb/gan/gan.ipynb](pytorch_ipynb/gan/gan.ipynb)
- [pytorch_ipynb/gan/wgan-1.ipynb](pytorch_ipynb/gan/wgan-1.ipynb)

</details>



This page documents the Generative Adversarial Network (GAN) implementations available in the deeplearning-models repository. The repository provides several variations of GANs, demonstrating different architectures and training techniques for generative modeling. This documentation focuses specifically on the PyTorch-based GAN implementations.

## Overview of GAN Architecture

GANs consist of two competing neural networks: a generator that creates synthetic data, and a discriminator that distinguishes between real and generated data. Through adversarial training, the generator learns to produce increasingly realistic samples.

### Basic GAN Architecture

```mermaid
graph LR
    Z["Random Noise\n(z ~ N(0,1))"] --> G["Generator"]
    G --> FI["Fake Images"]
    RI["Real Images"] --> D["Discriminator"]
    FI --> D
    D --> P["Real/Fake Prediction"]
    
    style Z fill:white,stroke:black
    style G fill:white,stroke:black
    style D fill:white,stroke:black
    style FI fill:white,stroke:black
    style RI fill:white,stroke:black
    style P fill:white,stroke:black
```

### GAN Training Process

```mermaid
graph TD
    subgraph "Train Discriminator"
        Z1["Random Noise"] --> G1["Generator (frozen)"]
        G1 --> FI1["Fake Images"]
        RI1["Real Images"] --> D1["Discriminator"]
        FI1 -->|"Label: 0"| D1
        RI1 -->|"Label: 1"| D1
        D1 --> DL["Discriminator Loss"]
        DL --> UD["Update Discriminator"]
    end
    
    subgraph "Train Generator"
        Z2["Random Noise"] --> G2["Generator"]
        G2 --> FI2["Fake Images"]
        FI2 -->|"Label: 1"| D2["Discriminator (frozen)"]
        D2 --> GL["Generator Loss"]
        GL --> UG["Update Generator"]
    end
    
    TD["Train Discriminator"] --> TG["Train Generator"]
    TG --> TD

    style Z1 fill:white,stroke:black
    style Z2 fill:white,stroke:black
    style G1 fill:white,stroke:black
    style G2 fill:white,stroke:black
    style D1 fill:white,stroke:black
    style D2 fill:white,stroke:black
    style FI1 fill:white,stroke:black
    style FI2 fill:white,stroke:black
    style RI1 fill:white,stroke:black
    style DL fill:white,stroke:black
    style GL fill:white,stroke:black
    style UD fill:white,stroke:black
    style UG fill:white,stroke:black
```

Sources: [pytorch_ipynb/gan/gan.ipynb:170-226](), [pytorch_ipynb/gan/wgan-1.ipynb:191-226]()

## GAN Implementations in the Repository

The repository includes four main GAN implementations, each with different architectures and training techniques:

1. Standard GAN (fully-connected)
2. Convolutional GAN (DCGAN-like)
3. Convolutional GAN with Label Smoothing
4. Wasserstein GAN (WGAN)

### Implementation Comparison

```mermaid
graph BT
    BaseGAN["Standard GAN\n(pytorch_ipynb/gan/gan.ipynb)"]
    ConvGAN["Convolutional GAN\n(pytorch_ipynb/gan/gan-conv.ipynb)"]
    SmoothGAN["Conv GAN with Label Smoothing\n(pytorch_ipynb/gan/gan-conv-smoothing.ipynb)"]
    WGAN["Wasserstein GAN\n(pytorch_ipynb/gan/wgan-1.ipynb)"]
    
    BaseGAN --> ConvGAN
    ConvGAN --> SmoothGAN
    BaseGAN --> WGAN
    
    style BaseGAN fill:white,stroke:black
    style ConvGAN fill:white,stroke:black
    style SmoothGAN fill:white,stroke:black
    style WGAN fill:white,stroke:black
```

Sources: [pytorch_ipynb/gan/gan.ipynb](), [pytorch_ipynb/gan/gan-conv.ipynb](), [pytorch_ipynb/gan/gan-conv-smoothing.ipynb](), [pytorch_ipynb/gan/wgan-1.ipynb]()

## Standard GAN

The standard GAN implementation uses fully-connected layers for both the generator and discriminator.

### Architecture

```mermaid
graph TD
    subgraph "Generator"
        Z["Latent Space\n(LATENT_DIM=75)"] --> FC1["Linear(75, 128)"]
        FC1 --> LR1["LeakyReLU"]
        LR1 --> DO1["Dropout(0.5)"]
        DO1 --> FC2["Linear(128, 784)"]
        FC2 --> T["Tanh()"]
        T --> FI["Fake Image\n(28×28)"]
    end
    
    subgraph "Discriminator"
        I["Image\n(784 pixels)"] --> FC3["Linear(784, 128)"]
        FC3 --> LR2["LeakyReLU"]
        LR2 --> DO2["Dropout(0.5)"]
        DO2 --> FC4["Linear(128, 1)"]
        FC4 --> S["Sigmoid()"]
        S --> P["Probability\n(Real: 1, Fake: 0)"]
    end
    
    style Z fill:white,stroke:black
    style FC1 fill:white,stroke:black
    style LR1 fill:white,stroke:black
    style DO1 fill:white,stroke:black
    style FC2 fill:white,stroke:black
    style T fill:white,stroke:black
    style FI fill:white,stroke:black
    style I fill:white,stroke:black
    style FC3 fill:white,stroke:black
    style LR2 fill:white,stroke:black
    style DO2 fill:white,stroke:black
    style FC4 fill:white,stroke:black
    style S fill:white,stroke:black
    style P fill:white,stroke:black
```

### Implementation Details

The standard GAN is defined in the `GAN` class, which contains both generator and discriminator networks:

```python
class GAN(torch.nn.Module):
    def __init__(self):
        super(GAN, self).__init__()
        
        self.generator = nn.Sequential(
            nn.Linear(LATENT_DIM, 128),
            nn.LeakyReLU(inplace=True),
            nn.Dropout(p=0.5),
            nn.Linear(128, IMG_SIZE),
            nn.Tanh()
        )
        
        self.discriminator = nn.Sequential(
            nn.Linear(IMG_SIZE, 128),
            nn.LeakyReLU(inplace=True),
            nn.Dropout(p=0.5),
            nn.Linear(128, 1),
            nn.Sigmoid()
        )
```

Training uses Binary Cross Entropy loss with Adam optimizer for both networks.

Sources: [pytorch_ipynb/gan/gan.ipynb:175-204]()

## Convolutional GAN

The convolutional GAN implementation uses transposed convolutions in the generator and convolutional layers in the discriminator, making it more suitable for image generation tasks.

### Architecture

```mermaid
graph TD
    subgraph "Generator"
        Z["Latent Space\n(LATENT_DIM=100)"] --> FC1["Linear(100, 3136)"]
        FC1 --> BN1["BatchNorm1d(3136)"]
        BN1 --> LR1["LeakyReLU"]
        LR1 --> RS["Reshape(64, 7, 7)"]
        RS --> CT1["ConvTranspose2d(64, 32, 3×3)"]
        CT1 --> BN2["BatchNorm2d(32)"]
        BN2 --> LR2["LeakyReLU"]
        LR2 --> CT2["ConvTranspose2d(32, 16, 3×3)"]
        CT2 --> BN3["BatchNorm2d(16)"]
        BN3 --> LR3["LeakyReLU"]
        LR3 --> CT3["ConvTranspose2d(16, 8, 3×3)"]
        CT3 --> BN4["BatchNorm2d(8)"]
        BN4 --> LR4["LeakyReLU"]
        LR4 --> CT4["ConvTranspose2d(8, 1, 2×2)"]
        CT4 --> T["Tanh()"]
        T --> FI["Fake Image\n(28×28)"]
    end
    
    subgraph "Discriminator"
        I["Image\n(1, 28, 28)"] --> C1["Conv2d(1, 8, 3×3)"]
        C1 --> BN5["BatchNorm2d(8)"]
        BN5 --> LR5["LeakyReLU"]
        LR5 --> C2["Conv2d(8, 32, 3×3)"]
        C2 --> BN6["BatchNorm2d(32)"]
        BN6 --> LR6["LeakyReLU"]
        LR6 --> FL["Flatten()"]
        FL --> FC2["Linear(7×7×32, 1)"]
        FC2 --> P["Probability"]
    end
    
    style Z fill:white,stroke:black
    style FC1 fill:white,stroke:black
    style BN1 fill:white,stroke:black
    style LR1 fill:white,stroke:black
    style RS fill:white,stroke:black
    style CT1 fill:white,stroke:black
    style BN2 fill:white,stroke:black
    style LR2 fill:white,stroke:black
    style CT2 fill:white,stroke:black
    style BN3 fill:white,stroke:black
    style LR3 fill:white,stroke:black
    style CT3 fill:white,stroke:black
    style BN4 fill:white,stroke:black
    style LR4 fill:white,stroke:black
    style CT4 fill:white,stroke:black
    style T fill:white,stroke:black
    style FI fill:white,stroke:black
    style I fill:white,stroke:black
    style C1 fill:white,stroke:black
    style BN5 fill:white,stroke:black
    style LR5 fill:white,stroke:black
    style C2 fill:white,stroke:black
    style BN6 fill:white,stroke:black
    style LR6 fill:white,stroke:black
    style FL fill:white,stroke:black
    style FC2 fill:white,stroke:black
    style P fill:white,stroke:black
```

### Implementation Details

The convolutional GAN includes helper classes for reshaping tensors:

```python
class Flatten(nn.Module):
    def forward(self, input):
        return input.view(input.size(0), -1)
    
class Reshape1(nn.Module):
    def forward(self, input):
        return input.view(input.size(0), 64, 7, 7)
```

The generator uses transposed convolutions with batch normalization and LeakyReLU activations, while the discriminator uses convolutional layers followed by similar normalization and activations.

Sources: [pytorch_ipynb/gan/gan-conv.ipynb:169-235]()

## Convolutional GAN with Label Smoothing

This implementation is identical to the convolutional GAN but incorporates label smoothing, a technique to improve training stability.

### Label Smoothing Technique

Label smoothing replaces the hard target for real images (1.0) with a softer value (0.9), which helps prevent the discriminator from becoming overly confident and improves generator training. This implementation is based on the techniques described in "Improved techniques for training GANs" by Salimans et al.

The core architecture remains the same as the convolutional GAN, but the training process is modified to use smoothed labels.

Sources: [pytorch_ipynb/gan/gan-conv-smoothing.ipynb:53-58](), [pytorch_ipynb/gan/gan-conv-smoothing.ipynb:177-247]()

## Wasserstein GAN

The Wasserstein GAN (WGAN) implementation uses a different loss function and training approach to improve stability.

### Key Differences from Standard GAN

1. Uses Wasserstein distance instead of Binary Cross Entropy
2. Removes sigmoid activation from the discriminator (now called "critic")
3. Uses labels -1 for real images and 1 for fake images (opposite of standard convention)
4. Clips weights to enforce Lipschitz constraint
5. Trains the critic multiple times for each generator update

### Architecture

```mermaid
graph TD
    subgraph "Generator"
        Z["Latent Space\n(LATENT_DIM=50)"] --> FC1["Linear(50, 128)"]
        FC1 --> LR1["LeakyReLU"]
        LR1 --> FC2["Linear(128, 784)"]
        FC2 --> T["Tanh()"]
        T --> FI["Fake Image\n(28×28)"]
    end
    
    subgraph "Critic (Discriminator)"
        I["Image\n(784 pixels)"] --> FC3["Linear(784, 128)"]
        FC3 --> LR2["LeakyReLU"]
        LR2 --> FC4["Linear(128, 1)"]
        FC4 --> W["Wasserstein Score\n(No Sigmoid)"]
    end
    
    style Z fill:white,stroke:black
    style FC1 fill:white,stroke:black
    style LR1 fill:white,stroke:black
    style FC2 fill:white,stroke:black
    style T fill:white,stroke:black
    style FI fill:white,stroke:black
    style I fill:white,stroke:black
    style FC3 fill:white,stroke:black
    style LR2 fill:white,stroke:black
    style FC4 fill:white,stroke:black
    style W fill:white,stroke:black
```

### WGAN Training Process

```mermaid
graph TD
    subgraph "Train Critic (Multiple Iterations)"
        Z1["Random Noise"] --> G1["Generator (frozen)"]
        G1 --> FI1["Fake Images"]
        RI1["Real Images"] --> C1["Critic"]
        FI1 -->|"Label: 1"| C1
        RI1 -->|"Label: -1"| C1
        C1 --> WL["Wasserstein Loss"]
        WL --> UC["Update Critic"]
        UC --> WC["Weight Clipping\n(-0.01 to 0.01)"]
    end
    
    subgraph "Train Generator (Once)"
        Z2["Random Noise"] --> G2["Generator"]
        G2 --> FI2["Fake Images"]
        FI2 --> C2["Critic (frozen)"]
        C2 --> GL["Generator Loss"]
        GL --> UG["Update Generator"]
    end
    
    TC["Train Critic"] --> TG["Train Generator"]
    TG --> TC
    
    style Z1 fill:white,stroke:black
    style Z2 fill:white,stroke:black
    style G1 fill:white,stroke:black
    style G2 fill:white,stroke:black
    style C1 fill:white,stroke:black
    style C2 fill:white,stroke:black
    style FI1 fill:white,stroke:black
    style FI2 fill:white,stroke:black
    style RI1 fill:white,stroke:black
    style WL fill:white,stroke:black
    style GL fill:white,stroke:black
    style UC fill:white,stroke:black
    style WC fill:white,stroke:black
    style UG fill:white,stroke:black
```

### Implementation Details

The Wasserstein loss function is defined as:

```python
def wasserstein_loss(y_true, y_pred):
    return torch.mean(y_true * y_pred)
```

The WGAN implementation uses a similar structure to the standard GAN but with the key differences noted above.

Sources: [pytorch_ipynb/gan/wgan-1.ipynb:191-225](), [pytorch_ipynb/gan/wgan-1.ipynb:56-66]()

## Comparison of GAN Implementations

| Feature | Standard GAN | Convolutional GAN | Conv GAN with Label Smoothing | Wasserstein GAN |
|---------|-------------|-------------------|------------------------------|----------------|
| **Generator Architecture** | Fully-connected layers | Transposed convolutions | Transposed convolutions | Fully-connected layers |
| **Discriminator Architecture** | Fully-connected layers | Convolutional layers | Convolutional layers | Fully-connected layers (no sigmoid) |
| **Loss Function** | Binary Cross Entropy | Binary Cross Entropy | Binary Cross Entropy | Wasserstein Distance |
| **Real Image Labels** | 1.0 | 1.0 | 0.9 | -1.0 |
| **Fake Image Labels** | 0.0 | 0.0 | 0.0 | 1.0 |
| **Special Techniques** | None | None | Label smoothing | Weight clipping, Multiple critic updates |
| **Latent Dimension** | 75 | 100 | 100 | 50 |
| **Learning Rate** | 0.001 | 0.0001 | 0.0001 | 0.0005 |

Sources: [pytorch_ipynb/gan/gan.ipynb:112-127](), [pytorch_ipynb/gan/gan-conv.ipynb:106-115](), [pytorch_ipynb/gan/gan-conv-smoothing.ipynb:117-127](), [pytorch_ipynb/gan/wgan-1.ipynb:126-139]()

## Hyperparameter Settings

| Implementation | Generator LR | Discriminator LR | Batch Size | Random Seed | Special Parameters |
|----------------|--------------|------------------|------------|-------------|-------------------|
| Standard GAN | 0.001 | 0.001 | 128 | 123 | None |
| Convolutional GAN | 0.0001 | 0.0001 | 128 | 42 | None |
| Conv GAN with Label Smoothing | 0.0001 | 0.0001 | 128 | 1 | Label smoothing (0.9) |
| Wasserstein GAN | 0.0005 | 0.0005 | 128 | 0 | Weight clip: 0.01, Critic iterations: 5 |

Sources: [pytorch_ipynb/gan/gan.ipynb:112-127](), [pytorch_ipynb/gan/gan-conv.ipynb:106-115](), [pytorch_ipynb/gan/gan-conv-smoothing.ipynb:117-127](), [pytorch_ipynb/gan/wgan-1.ipynb:126-139]()

## Conclusion

The GAN implementations in this repository provide a comprehensive set of examples ranging from simple fully-connected architectures to more advanced techniques like convolutional networks, label smoothing, and Wasserstein distance. These implementations demonstrate the evolution of GAN techniques and provide a practical foundation for understanding and experimenting with generative adversarial networks.

---

# Page: Helper Functions and Utilities

# Helper Functions and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch_ipynb/helper_data.py](pytorch_ipynb/helper_data.py)
- [pytorch_ipynb/helper_evaluate.py](pytorch_ipynb/helper_evaluate.py)
- [pytorch_ipynb/helper_train.py](pytorch_ipynb/helper_train.py)
- [pytorch_ipynb/helper_utils.py](pytorch_ipynb/helper_utils.py)
- [pytorch_ipynb/mechanics/deterministic_benchmark.ipynb](pytorch_ipynb/mechanics/deterministic_benchmark.ipynb)
- [pytorch_ipynb/mechanics/deterministic_benchmark_utils.py](pytorch_ipynb/mechanics/deterministic_benchmark_utils.py)
- [pytorch_ipynb/mechanics/figures/gradient-checkpointing-1.png](pytorch_ipynb/mechanics/figures/gradient-checkpointing-1.png)
- [pytorch_ipynb/mechanics/figures/gradient-checkpointing-2.png](pytorch_ipynb/mechanics/figures/gradient-checkpointing-2.png)
- [pytorch_ipynb/mechanics/figures/gradient-checkpointing-3.png](pytorch_ipynb/mechanics/figures/gradient-checkpointing-3.png)
- [pytorch_ipynb/mechanics/gradient-checkpointing-nin.ipynb](pytorch_ipynb/mechanics/gradient-checkpointing-nin.ipynb)
- [pytorch_ipynb/mechanics/model-pipeline-vgg16.ipynb](pytorch_ipynb/mechanics/model-pipeline-vgg16.ipynb)

</details>



## Purpose and Scope

This page documents the utility functions provided by the deeplearning-models repository for training, evaluating, and loading data for deep learning models in PyTorch. These helper functions abstract common operations to simplify code, improve maintainability, and ensure consistency across experiments.

For information about PyTorch Lightning implementations that build upon these utilities, please refer to the [PyTorch Lightning Models](#3) section.

## Helper Function Overview

The following diagram illustrates the organization of helper functions in the repository:

```mermaid
graph TD
    A["Helper Functions and Utilities"] --> B["Training Helpers"]
    A --> C["Evaluation Helpers"]
    A --> D["Data Helpers"]
    A --> E["Utility Helpers"]
    
    B --> B1["train_classifier_simple_v1"]
    B --> B2["train_classifier_simple_v2"]
    
    C --> C1["compute_accuracy"]
    C --> C2["compute_epoch_loss"]
    C --> C3["compute_confusion_matrix"]
    
    D --> D1["get_dataloaders_mnist"]
    D --> D2["get_dataloaders_cifar10"]
    D --> D3["UnNormalize"]
    
    E --> E1["set_all_seeds"]
    E --> E2["set_deterministic"]
```

Sources: [pytorch_ipynb/helper_train.py](), [pytorch_ipynb/helper_evaluate.py](), [pytorch_ipynb/helper_data.py](), [pytorch_ipynb/helper_utils.py]()

## Training Functions

The repository provides helper functions for training classifiers with different levels of customization.

### train_classifier_simple_v1

The `train_classifier_simple_v1` function implements a basic training loop for classifier models, handling training and validation, metric tracking, and progress logging.

```
Function signature:
train_classifier_simple_v1(num_epochs, model, optimizer, device, 
                           train_loader, valid_loader=None, 
                           loss_fn=None, logging_interval=100, 
                           skip_epoch_stats=False)
```

| Parameter | Description |
|-----------|-------------|
| `num_epochs` | Number of epochs to train for |
| `model` | PyTorch model to train |
| `optimizer` | PyTorch optimizer to use |
| `device` | Device to train on (CPU or GPU) |
| `train_loader` | DataLoader for training data |
| `valid_loader` | DataLoader for validation data (optional) |
| `loss_fn` | Loss function to use (defaults to cross-entropy) |
| `logging_interval` | How often to log training progress (in batches) |
| `skip_epoch_stats` | Whether to skip computing epoch statistics |

Returns:
- Dictionary with training and validation metrics including loss per batch, accuracy per epoch, and loss per epoch.

Sources: [pytorch_ipynb/helper_train.py:15-82]()

### train_classifier_simple_v2

The `train_classifier_simple_v2` function provides more advanced training features like model saving and learning rate scheduling.

```
Function signature:
train_classifier_simple_v2(model, num_epochs, train_loader,
                           valid_loader, test_loader, optimizer,
                           device, logging_interval=50,
                           best_model_save_path=None,
                           scheduler=None,
                           skip_train_acc=False,
                           scheduler_on='valid_acc')
```

| Parameter | Description |
|-----------|-------------|
| `model` | PyTorch model to train |
| `num_epochs` | Number of epochs to train for |
| `train_loader` | DataLoader for training data |
| `valid_loader` | DataLoader for validation data |
| `test_loader` | DataLoader for test data |
| `optimizer` | PyTorch optimizer to use |
| `device` | Device to train on (CPU or GPU) |
| `logging_interval` | How often to log training progress |
| `best_model_save_path` | Path to save the best model (optional) |
| `scheduler` | Learning rate scheduler (optional) |
| `skip_train_acc` | Whether to skip computing training accuracy |
| `scheduler_on` | Metric to use for scheduler (`valid_acc` or `minibatch_loss`) |

Returns:
- Tuple of (minibatch_loss_list, train_acc_list, valid_acc_list)

Sources: [pytorch_ipynb/helper_train.py:85-162]()

## Evaluation Functions

The following functions help evaluate model performance with standardized metrics.

### compute_accuracy

Computes the accuracy of a model on a dataset.

```
Function signature:
compute_accuracy(model, data_loader, device)
```

| Parameter | Description |
|-----------|-------------|
| `model` | PyTorch model to evaluate |
| `data_loader` | DataLoader for evaluation data |
| `device` | Device to evaluate on (CPU or GPU) |

Returns:
- Accuracy as a percentage (tensor)

Sources: [pytorch_ipynb/helper_evaluate.py:7-22]()

### compute_epoch_loss

Computes the average loss of a model on a dataset.

```
Function signature:
compute_epoch_loss(model, data_loader, device)
```

| Parameter | Description |
|-----------|-------------|
| `model` | PyTorch model to evaluate |
| `data_loader` | DataLoader for evaluation data |
| `device` | Device to evaluate on (CPU or GPU) |

Returns:
- Average loss (tensor)

Sources: [pytorch_ipynb/helper_evaluate.py:25-40]()

### compute_confusion_matrix

Computes the confusion matrix for a model on a dataset.

```
Function signature:
compute_confusion_matrix(model, data_loader, device)
```

| Parameter | Description |
|-----------|-------------|
| `model` | PyTorch model to evaluate |
| `data_loader` | DataLoader for evaluation data |
| `device` | Device to evaluate on (CPU or GPU) |

Returns:
- Confusion matrix as a NumPy array

Sources: [pytorch_ipynb/helper_evaluate.py:43-73]()

## Data Loading Functions

The repository provides standardized functions for loading common datasets.

### UnNormalize

The `UnNormalize` class provides a way to unnormalize tensors that have been normalized with mean and standard deviation.

```python
class UnNormalize(object):
    def __init__(self, mean, std):
        self.mean = mean
        self.std = std

    def __call__(self, tensor):
        """
        Reverses the normalization applied to a tensor
        """
        for t, m, s in zip(tensor, self.mean, self.std):
            t.mul_(s).add_(m)
        return tensor
```

This is particularly useful for visualizing normalized images.

Sources: [pytorch_ipynb/helper_data.py:9-26]()

### get_dataloaders_mnist

Creates DataLoader objects for the MNIST dataset with optional validation split.

```
Function signature:
get_dataloaders_mnist(batch_size, num_workers=0,
                      validation_fraction=None,
                      train_transforms=None,
                      test_transforms=None)
```

| Parameter | Description |
|-----------|-------------|
| `batch_size` | Number of samples per batch |
| `num_workers` | Number of subprocesses for data loading |
| `validation_fraction` | Fraction of training data to use for validation |
| `train_transforms` | Transformations to apply to training data |
| `test_transforms` | Transformations to apply to test data |

Returns:
- If `validation_fraction` is None: (train_loader, test_loader)
- Otherwise: (train_loader, valid_loader, test_loader)

Sources: [pytorch_ipynb/helper_data.py:29-87]()

### get_dataloaders_cifar10

Creates DataLoader objects for the CIFAR-10 dataset with optional validation split.

```
Function signature:
get_dataloaders_cifar10(batch_size, num_workers=0,
                        validation_fraction=None,
                        train_transforms=None,
                        test_transforms=None)
```

| Parameter | Description |
|-----------|-------------|
| `batch_size` | Number of samples per batch |
| `num_workers` | Number of subprocesses for data loading |
| `validation_fraction` | Fraction of training data to use for validation |
| `train_transforms` | Transformations to apply to training data |
| `test_transforms` | Transformations to apply to test data |

Returns:
- If `validation_fraction` is None: (train_loader, test_loader)
- Otherwise: (train_loader, valid_loader, test_loader)

Sources: [pytorch_ipynb/helper_data.py:90-148]()

## Utility Functions for Reproducibility

The repository includes utility functions to ensure reproducible results across runs.

### set_all_seeds

Sets all random seeds for reproducibility across different libraries.

```
Function signature:
set_all_seeds(seed)
```

| Parameter | Description |
|-----------|-------------|
| `seed` | Seed value to use |

This function sets random seeds for:
- `os.environ["PL_GLOBAL_SEED"]` (for PyTorch Lightning)
- `random.seed`
- `np.random.seed`
- `torch.manual_seed`
- `torch.cuda.manual_seed_all`

Sources: [pytorch_ipynb/helper_utils.py:7-12]()

### set_deterministic

Configures PyTorch for deterministic behavior.

```
Function signature:
set_deterministic()
```

This function:
- Disables cuDNN benchmark mode (`torch.backends.cudnn.benchmark = False`)
- Enables deterministic cuDNN algorithms (`torch.backends.cudnn.deterministic = True`)
- Enables fully deterministic PyTorch behavior (`torch.set_deterministic(True)`)

Sources: [pytorch_ipynb/helper_utils.py:15-19](), [pytorch_ipynb/mechanics/deterministic_benchmark.ipynb:108-112]()

## Training Workflow Integration

The following diagram illustrates how the helper functions integrate into a typical deep learning workflow:

```mermaid
sequenceDiagram
    participant User
    participant DataHelpers as "Data Helpers"
    participant TrainHelpers as "Training Helpers"
    participant EvalHelpers as "Evaluation Helpers"
    participant UtilHelpers as "Util Helpers"
    
    User->>UtilHelpers: set_all_seeds(seed)
    User->>UtilHelpers: set_deterministic()
    
    User->>DataHelpers: get_dataloaders_cifar10(batch_size, ...)
    DataHelpers-->>User: train_loader, valid_loader, test_loader
    
    User->>TrainHelpers: train_classifier_simple_v1(num_epochs, model, ...)
    
    loop For each epoch
        TrainHelpers->>TrainHelpers: Train model on batches
        TrainHelpers->>EvalHelpers: compute_accuracy(model, train_loader, ...)
        TrainHelpers->>EvalHelpers: compute_epoch_loss(model, train_loader, ...)
        TrainHelpers->>EvalHelpers: compute_accuracy(model, valid_loader, ...)
        TrainHelpers->>EvalHelpers: compute_epoch_loss(model, valid_loader, ...)
        TrainHelpers-->>User: Log progress
    end
    
    TrainHelpers-->>User: Return training metrics
    
    User->>EvalHelpers: compute_accuracy(model, test_loader, device)
    User->>EvalHelpers: compute_confusion_matrix(model, test_loader, device)
```

Sources: [pytorch_ipynb/mechanics/deterministic_benchmark.ipynb:209-227]()

## Example Usage

### Training a ResNet-101 Model

The following example from the deterministic benchmark notebook demonstrates how to use the helper functions to train a ResNet-101 model on CIFAR-10:

```python
# Set random seed for reproducibility
set_all_seeds(random_seed)

# Get data loaders with 10% validation split
train_loader, valid_loader, test_loader = get_dataloaders_cifar10(
    batch_size, 
    num_workers=0, 
    validation_fraction=0.1)

# Create model and optimizer
model = resnet101(num_classes, grayscale=False)
model = model.to(DEVICE)
optimizer = torch.optim.Adam(model.parameters(), lr=learning_rate)

# Train the model with built-in validation
log_dict = train_classifier_simple_v1(
    num_epochs=num_epochs, 
    model=model, 
    optimizer=optimizer, 
    device=DEVICE, 
    train_loader=train_loader, 
    valid_loader=valid_loader, 
    logging_interval=200)
```

Sources: [pytorch_ipynb/mechanics/deterministic_benchmark.ipynb:209-227]()

## Performance Considerations

### Impact of Deterministic Mode

The `deterministic_benchmark.ipynb` notebook benchmarks the performance impact of enabling deterministic behavior in PyTorch:

| Configuration | Training Time (minutes) |
|---------------|-------------------------|
| Standard mode | 61.16 |
| Deterministic mode | 61.35 |

While the overhead is minimal in this specific benchmark, it can be more significant for larger models or datasets. Deterministic mode should generally be enabled for research and reproducibility, but can be disabled for production training if maximum performance is required.

Sources: [pytorch_ipynb/mechanics/deterministic_benchmark.ipynb:517-518](), [pytorch_ipynb/mechanics/deterministic_benchmark.ipynb:866-867]()

## Repository Integration

The following diagram shows how these helper functions are used throughout the repository:

```mermaid
graph TD
    A["Repository Notebooks"] --> B["Data Loading"]
    A --> C["Model Definition"]
    A --> D["Training"]
    A --> E["Evaluation"]
    
    B --> F["helper_data.py Functions"]
    F --> F1["get_dataloaders_mnist"]
    F --> F2["get_dataloaders_cifar10"]
    
    D --> G["helper_train.py Functions"]
    G --> G1["train_classifier_simple_v1"]
    G --> G2["train_classifier_simple_v2"]
    
    E --> H["helper_evaluate.py Functions"]
    H --> H1["compute_accuracy"]
    H --> H2["compute_epoch_loss"]
    H --> H3["compute_confusion_matrix"]
    
    D --> I["helper_utils.py Functions"]
    I --> I1["set_all_seeds"]
    I --> I2["set_deterministic"]
    
    G1 -.-> H1
    G1 -.-> H2
    G2 -.-> H1
    G2 -.-> H2
```

Sources: [pytorch_ipynb/mechanics/deterministic_benchmark.ipynb](), [pytorch_ipynb/mechanics/model-pipeline-vgg16.ipynb](), [pytorch_ipynb/helper_train.py](), [pytorch_ipynb/helper_evaluate.py](), [pytorch_ipynb/helper_data.py](), [pytorch_ipynb/helper_utils.py]()

## Summary

The helper functions provided by the deeplearning-models repository offer a standardized framework for:

1. **Loading common datasets** with optional validation splits
2. **Training models** with configurable parameters and built-in evaluation
3. **Evaluating models** with common metrics like accuracy and confusion matrices
4. **Ensuring reproducibility** through seed setting and deterministic behavior

These utilities significantly reduce the amount of boilerplate code needed for experiments and ensure consistency across different model implementations, making the repository more maintainable and the experiments more reproducible.

Sources: [pytorch_ipynb/helper_train.py](), [pytorch_ipynb/helper_evaluate.py](), [pytorch_ipynb/helper_data.py](), [pytorch_ipynb/helper_utils.py]()

---

# Page: PyTorch Lightning Models

# PyTorch Lightning Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch_ipynb/lightning/lightning-mlp.ipynb](pytorch_ipynb/lightning/lightning-mlp.ipynb)
- [pytorch_ipynb/lightning/lightning-mlp_images/1.png](pytorch_ipynb/lightning/lightning-mlp_images/1.png)
- [pytorch_ipynb/lightning/lightning-mlp_images/2.png](pytorch_ipynb/lightning/lightning-mlp_images/2.png)
- [templates/pytorch_lightning/submit_command.sh](templates/pytorch_lightning/submit_command.sh)
- [templates/pytorch_lightning/template_classification_basic.ipynb](templates/pytorch_lightning/template_classification_basic.ipynb)
- [templates/pytorch_lightning/tune_classification_basic.py](templates/pytorch_lightning/tune_classification_basic.py)

</details>



This page documents the PyTorch Lightning implementation patterns used in the deeplearning-models repository. PyTorch Lightning provides a higher-level, structured API built on top of PyTorch that reduces boilerplate code and standardizes the training workflow while providing many features like automatic device management, logging, and checkpointing out of the box.

For information about standard PyTorch implementations in this repository, see [PyTorch Models](#2).

## Implementation Pattern Overview

The repository follows a consistent pattern when implementing models with PyTorch Lightning, where standard PyTorch models are either wrapped by or converted into Lightning modules.

```mermaid
graph TD
    subgraph "Implementation Pattern"
        PTM["PyTorchModel (nn.Module)"] --> LM["LightningModel (pl.LightningModule)"]
        DM["DataModule (pl.LightningDataModule)"] --> TR["pl.Trainer"]
        LM --> TR
        CB["Callbacks"] --> TR
        LG["Logger"] --> TR
        TR --> FIT["trainer.fit()"]
        TR --> TEST["trainer.test()"]
    end
```

The primary advantage of this approach is the clear separation between:
- Model architecture (research code)
- Training logic (engineering code)

Sources: [templates/pytorch_lightning/tune_classification_basic.py:46-70](). [templates/pytorch_lightning/tune_classification_basic.py:76-146]().

## Core Components

### LightningModule

The `LightningModule` class is the central component that encapsulates a PyTorch model and defines the training procedures:

```mermaid
graph TD
    subgraph "LightningModule Structure"
        LM["LightningModule"]
        LM --> F["forward() - Model inference"]
        LM --> TS["training_step() - Training loop logic"]
        LM --> VS["validation_step() - Validation logic"]
        LM --> TE["test_step() - Testing logic"]
        LM --> CO["configure_optimizers() - Set up optimizers"]
        
        MTR["Metrics Tracking"]
        MTR --> TA["train_acc (Accuracy metric)"]
        MTR --> VA["valid_acc (Accuracy metric)"]
        MTR --> TestA["test_acc (Accuracy metric)"]
        
        LM --> MTR
        LM --> SS["_shared_step() - Common computation"]
    end
```

The repository typically implements one of two patterns:

1. **Wrapper Pattern**: A PyTorch model is passed to the Lightning module constructor
2. **Inheritance Pattern**: A model directly inherits from `LightningModule`

Sources: [templates/pytorch_lightning/tune_classification_basic.py:76-146](). [pytorch_ipynb/lightning/lightning-mlp.ipynb:78-143]().

### DataModule

The `DataModule` class standardizes how data is:
- Downloaded
- Processed
- Split
- Loaded during training, validation, and testing

```mermaid
graph TD
    subgraph "DataModule Structure"
        DM["DataModule"]
        DM --> PD["prepare_data() - Download once"]
        DM --> S["setup() - Split data"]
        DM --> TDL["train_dataloader() - Create training loader"]
        DM --> VDL["val_dataloader() - Create validation loader"]
        DM --> TestDL["test_dataloader() - Create test loader"]
        
        DS["MNIST Dataset"] --> S
        S --> TR["Training Split"]
        S --> VA["Validation Split"] 
        S --> TE["Test Split"]
        
        TR --> TDL
        VA --> VDL
        TE --> TestDL
    end
```

Sources: [templates/pytorch_lightning/tune_classification_basic.py:154-210]().

### Trainer

The `Trainer` class handles the execution of the training, validation, and testing loops:

- Manages device placement (CPU/GPU/TPU)
- Handles distributed training
- Provides callbacks for checkpointing, early stopping, etc.
- Logs metrics and progress

```python
trainer = pl.Trainer(
    max_epochs=NUM_EPOCHS,
    callbacks=callbacks,
    accelerator="auto",  # Uses GPUs or TPUs if available
    devices="auto",      # Uses all available devices
    logger=logger,
    deterministic=True,
    log_every_n_steps=10,
)
```

Sources: [templates/pytorch_lightning/tune_classification_basic.py:229-238]().

## Implementation Patterns in Detail

### Wrapper Approach Example

In this pattern, a standard PyTorch model is wrapped inside a `LightningModule`:

```python
# Regular PyTorch Module
class PyTorchModel(torch.nn.Module):
    def __init__(self, input_size, hidden_units, num_classes):
        super().__init__()
        # Model architecture definition...
        
    def forward(self, x):
        # Forward pass implementation...
        return x

# LightningModule that receives a PyTorch model as input
class LightningModel(pl.LightningModule):
    def __init__(self, model, learning_rate):
        super().__init__()
        self.learning_rate = learning_rate
        self.model = model  # The inherited PyTorch module
        
        # Set up metrics
        self.train_acc = torchmetrics.Accuracy()
        self.valid_acc = torchmetrics.Accuracy()
        self.test_acc = torchmetrics.Accuracy()
        
    def forward(self, x):
        return self.model(x)
        
    # Training, validation, test steps, etc.
```

This approach is particularly useful for adapting existing PyTorch models to the Lightning framework without modifying their architecture.

Sources: [templates/pytorch_lightning/tune_classification_basic.py:46-70](). [templates/pytorch_lightning/tune_classification_basic.py:76-146]().

### Inheritance Approach Example

In this pattern, the model directly inherits from `LightningModule`:

```python
class MultiLayerPerceptron(pl.LightningModule):
    def __init__(self, image_shape=(1, 28, 28), hidden_units=(32, 16)):
        super().__init__()
        
        # Set up metrics
        self.train_acc = Accuracy()
        self.valid_acc = Accuracy()
        self.test_acc = Accuracy()
        
        # Model architecture definition directly in the LightningModule
        input_size = image_shape[0] * image_shape[1] * image_shape[2] 
        all_layers = [nn.Flatten()]
        for hidden_unit in hidden_units: 
            layer = nn.Linear(input_size, hidden_unit) 
            all_layers.append(layer) 
            all_layers.append(nn.ReLU()) 
            input_size = hidden_unit 
        
        all_layers.append(nn.Linear(hidden_units[-1], 10)) 
        all_layers.append(nn.Softmax(dim=1)) 
        self.model = nn.Sequential(*all_layers)
        
    def forward(self, x):
        x = self.model(x)
        return x
        
    # Training, validation, test steps, etc.
```

This approach is cleaner when developing new models from scratch specifically for Lightning.

Sources: [pytorch_ipynb/lightning/lightning-mlp.ipynb:78-143]().

## Training Process

The complete training process combines all the components:

```mermaid
graph TD
    subgraph "Training Setup"
        PTM["PyTorchModel"] --> LM["LightningModel"]
        DM["DataModule"] --> TR["Trainer"]
        LM --> TR
        CB["Callbacks"] --> TR
    end
    
    subgraph "Training Execution"
        TR --> FIT["trainer.fit(model, datamodule)"]
        FIT --> Train["Training Loop"]
        FIT --> Valid["Validation Loop"]
        TR --> TEST["trainer.test(model, datamodule)"]
    end
    
    subgraph "Outputs"
        Train --> Log["Logs"]
        Valid --> CP["Checkpoints"]
        TEST --> Results["Test Results"]
    end
```

Example training setup:

```python
# Create PyTorch model
pytorch_model = PyTorchModel(input_size=28*28, hidden_units=(128, 256), num_classes=10)

# Wrap in Lightning module
lightning_model = LightningModel(pytorch_model, learning_rate=LEARNING_RATE)

# Set up callbacks
callbacks = [
    ModelCheckpoint(save_top_k=1, mode="max", monitor="valid_acc")
]
logger = CSVLogger(save_dir="logs/", name="my-model")

# Initialize data module
data_module = DataModule(data_path="./data")

# Create trainer
trainer = pl.Trainer(
    max_epochs=NUM_EPOCHS,
    callbacks=callbacks,
    accelerator="auto",
    devices="auto",
    logger=logger,
    deterministic=True,
)

# Train and evaluate
trainer.fit(model=lightning_model, datamodule=data_module)
trainer.test(model=lightning_model, datamodule=data_module, ckpt_path="best")
```

Sources: [templates/pytorch_lightning/tune_classification_basic.py:217-250]().

## Advanced Features

### Callbacks

Callbacks provide hooks to customize the training procedure:

```python
callbacks = [
    ModelCheckpoint(save_top_k=1, mode="max", monitor="valid_acc"),
    # More callbacks as needed
]
```

Sources: [templates/pytorch_lightning/tune_classification_basic.py:221-223]().

### Metrics Tracking

The repository uses `torchmetrics` for standardized metrics calculation:

```python
# Setup in __init__
self.train_acc = torchmetrics.Accuracy()
self.valid_acc = torchmetrics.Accuracy()
self.test_acc = torchmetrics.Accuracy()

# In validation_step:
self.valid_acc(predicted_labels, true_labels)
self.log("valid_acc", self.valid_acc, on_epoch=True, on_step=False, prog_bar=True)
```

Sources: [templates/pytorch_lightning/tune_classification_basic.py:92-94](). [templates/pytorch_lightning/tune_classification_basic.py:129-137]().

### Hyperparameter Tuning

The repository includes examples of hyperparameter tuning with Lightning:

```bash
grid run \
--instance_type 2_m60_8gb \
--framework lightning \
--gpus 2 \
tune_classification_basic.py \
--learning_rate "[0.0001, 0.0005, 0.001, 0.005, 0.01, 0.05]" \
--batch_size "[64, 128, 256]" \
--epochs 20
```

Sources: [templates/pytorch_lightning/submit_command.sh:1-8]().

## Key Benefits of PyTorch Lightning

The repository's use of PyTorch Lightning demonstrates several advantages:

1. **Reduced Boilerplate**: Common training code is standardized and reused
2. **Device Agnostic**: Code runs on CPU/GPU/TPU without changes
3. **Separation of Concerns**: Model architecture is isolated from training mechanics
4. **Reproducibility**: The `deterministic=True` flag ensures reproducible results
5. **Built-in Features**: Logging, checkpointing, and early stopping are handled automatically
6. **Modularity**: Models and data pipelines are easily swappable

Sources: [templates/pytorch_lightning/tune_classification_basic.py:76-146](). [templates/pytorch_lightning/tune_classification_basic.py:229-238]().

## Conclusion

PyTorch Lightning implementations in this repository showcase how to convert standard PyTorch models to a more structured framework, making the code more maintainable and easier to understand. The pattern consistently used throughout the repository provides a template for implementing new models with PyTorch Lightning.

For examples of specific model implementations using Lightning, see the related sections on [MLP with PyTorch Lightning](#3.1) and [CNN with PyTorch Lightning](#3.2).

---

# Page: MLP with PyTorch Lightning

# MLP with PyTorch Lightning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch-lightning_ipynb/mlp/mlp-basic.ipynb](pytorch-lightning_ipynb/mlp/mlp-basic.ipynb)
- [pytorch-lightning_ipynb/mlp/mlp-batchnorm.ipynb](pytorch-lightning_ipynb/mlp/mlp-batchnorm.ipynb)
- [pytorch-lightning_ipynb/mlp/mlp-dropout.ipynb](pytorch-lightning_ipynb/mlp/mlp-dropout.ipynb)

</details>



This page documents the implementation of Multilayer Perceptrons (MLPs) using PyTorch Lightning in the deeplearning-models repository. It covers the basic structure of MLPs, how they're implemented in PyTorch and PyTorch Lightning, and explores variations with regularization techniques such as batch normalization and dropout.

For information about CNN implementations using PyTorch Lightning, see the [CNN with PyTorch Lightning](#3.2) page.

## Overview of MLP Architecture

Multilayer Perceptrons are feedforward neural networks consisting of an input layer, one or more hidden layers, and an output layer. In the repository implementations, MLPs are used for image classification on the MNIST dataset.

MLP Architecture
```mermaid
graph LR
    A["Input Layer (784 nodes)"] --> B["Hidden Layer 1 (128 nodes)"]
    B --> C["Hidden Layer 2 (256 nodes)"]
    C --> D["Output Layer (10 nodes)"]
```

Sources: [pytorch-lightning_ipynb/mlp/mlp-basic.ipynb:233-256]()

## Implementation Components

The MLP implementation is divided into two main components:

1. A PyTorch model (`PyTorchModel`) that defines the neural network architecture
2. A PyTorch Lightning module (`LightningModel`) that wraps the PyTorch model and handles training logic

PyTorch and PyTorch Lightning Component Relationship
```mermaid
classDiagram
    class PyTorchModel {
        +__init__(input_size, hidden_units, num_classes)
        +forward(x)
        -layers: torch.nn.Sequential
    }
    
    class LightningModel {
        +__init__(model, learning_rate)
        +forward(x)
        +_shared_step(batch)
        +training_step(batch, batch_idx)
        +validation_step(batch, batch_idx)
        +test_step(batch, batch_idx)
        +configure_optimizers()
        -model: PyTorchModel
        -learning_rate: float
        -train_acc: torchmetrics.Accuracy
        -valid_acc: torchmetrics.Accuracy
        -test_acc: torchmetrics.Accuracy
    }
    
    PyTorchModel <-- LightningModel : contains
```

Sources: 
- PyTorchModel: [pytorch-lightning_ipynb/mlp/mlp-basic.ipynb:234-256]()
- LightningModel: [pytorch-lightning_ipynb/mlp/mlp-basic.ipynb:300-375]()

### PyTorch Model

The `PyTorchModel` class defines the neural network architecture. It creates a sequence of linear layers with ReLU activations. Different implementations include additional components like batch normalization or dropout.

```mermaid
graph TD
    A["PyTorchModel.__init__"] --> B["Create layers list"]
    B --> C["Add linear layers"]
    C --> D["Add activations (ReLU)"]
    D --> E["Create output layer"]
    E --> F["Combine into Sequential module"]
    
    G["PyTorchModel.forward"] --> H["Flatten input"]
    H --> I["Pass through layers"]
    I --> J["Return logits"]
```

Sources: [pytorch-lightning_ipynb/mlp/mlp-basic.ipynb:234-256]()

### PyTorch Lightning Module

The `LightningModel` class is a PyTorch Lightning module that wraps the PyTorch model. It handles:

- Training loop logic
- Computing and logging metrics
- Configuring optimizers
- Managing device placement

```mermaid
graph TD
    A["LightningModel"] --> B["_shared_step"]
    B --> C["forward pass"]
    B --> D["compute loss"]
    B --> E["compute predicted labels"]
    
    A --> F["training_step"]
    F --> B
    F --> G["log train metrics"]
    
    A --> H["validation_step"]
    H --> B
    H --> I["log validation metrics"]
    
    A --> J["test_step"]
    J --> B
    J --> K["log test metrics"]
    
    A --> L["configure_optimizers"]
    L --> M["return Adam optimizer"]
```

Sources: [pytorch-lightning_ipynb/mlp/mlp-basic.ipynb:300-375]()

## MLP Variations

The repository includes three variations of the MLP implementation:

### 1. Basic MLP

A simple MLP with linear layers and ReLU activations.

```mermaid
graph TD
    A["Input (28×28=784)"] --> B["Linear (784→128)"]
    B --> C["ReLU"]
    C --> D["Linear (128→256)"]
    D --> E["ReLU"]
    E --> F["Linear (256→10)"]
```

Sources: [pytorch-lightning_ipynb/mlp/mlp-basic.ipynb:234-256]()

### 2. MLP with Batch Normalization

Adds batch normalization after each linear layer to normalize activations, which can accelerate training and improve performance.

```mermaid
graph TD
    A["Input (28×28=784)"] --> B["Linear (784→128)"]
    B --> C["BatchNorm1d(128)"]
    C --> D["ReLU"]
    D --> E["Linear (128→256)"]
    E --> F["BatchNorm1d(256)"]
    F --> G["ReLU"]
    G --> H["Linear (256→10)"]
```

Sources: [pytorch-lightning_ipynb/mlp/mlp-batchnorm.ipynb:233-261]()

### 3. MLP with Dropout

Adds dropout layers after activations to randomly disable neurons during training, which helps prevent overfitting.

```mermaid
graph TD
    A["Input (28×28=784)"] --> B["Linear (784→128)"]
    B --> C["ReLU"]
    C --> D["Dropout(p=0.5)"]
    D --> E["Linear (128→256)"]
    E --> F["ReLU"]
    F --> G["Dropout(p=0.5)"]
    G --> H["Linear (256→10)"]
```

Sources: [pytorch-lightning_ipynb/mlp/mlp-dropout.ipynb:233-262]()

## Hyperparameters and Configuration

All three MLP implementations share common hyperparameters:

| Hyperparameter | Value | Description |
|----------------|-------|-------------|
| HIDDEN_UNITS | (128, 256) | Defines sizes of hidden layers |
| BATCH_SIZE | 256 | Number of samples per training batch |
| NUM_EPOCHS | 10 | Number of complete passes through the dataset |
| LEARNING_RATE | 0.005 | Controls step size in optimization |
| NUM_WORKERS | 4 | Number of subprocesses for data loading |
| DROPOUT_PROBA | 0.5 | Probability of neuron dropout (dropout model only) |

Sources: 
- [pytorch-lightning_ipynb/mlp/mlp-basic.ipynb:161-165]()
- [pytorch-lightning_ipynb/mlp/mlp-dropout.ipynb:164-169]()

## Data Pipeline

The implementations use the MNIST dataset for training and evaluation. The data flow through the system is as follows:

```mermaid
graph TD
    A["torchvision.datasets.MNIST"] --> B["torch.utils.data.DataLoader"]
    B --> C["train_loader"] 
    B --> D["test_loader"]
    
    C --> E["LightningModel.training_step"]
    D --> F["LightningModel.test_step"]
    
    E --> G["Loss computation"]
    G --> H["Backpropagation"]
    H --> I["Parameter updates"]
    
    F --> J["Compute test accuracy"]
```

Sources: [pytorch-lightning_ipynb/mlp/mlp-basic.ipynb:460-508]()

## Training Process

PyTorch Lightning simplifies the training process through its `Trainer` class, which handles loops, device management, and checkpointing.

```mermaid
graph TD
    A["Create PyTorchModel instance"] --> B["Create LightningModel instance"]
    B --> C["Create Lightning Trainer"]
    C --> D["trainer.fit(model, train_loader)"]
    D --> E["Training for NUM_EPOCHS"]
    E --> F["trainer.test(model, test_loader)"]
    F --> G["Final test accuracy"]
```

Sources: [pytorch-lightning_ipynb/mlp/mlp-basic.ipynb:600-650]()

## Implementation Comparison

The following table compares the three MLP implementations:

| Implementation | Key Features | Advantages | Use Case |
|----------------|--------------|------------|----------|
| Basic MLP | Linear layers with ReLU activations | Simplicity, baseline performance | Understanding basic neural networks |
| MLP with BatchNorm | Adds batch normalization after linear layers | Faster convergence, handles internal covariate shift | Deeper networks, faster training |
| MLP with Dropout | Adds dropout layers after activations | Better generalization, prevents overfitting | When training data is limited |

Sources:
- Basic MLP: [pytorch-lightning_ipynb/mlp/mlp-basic.ipynb:234-256]()
- MLP with Batch Normalization: [pytorch-lightning_ipynb/mlp/mlp-batchnorm.ipynb:246-261]()
- MLP with Dropout: [pytorch-lightning_ipynb/mlp/mlp-dropout.ipynb:242-262]()

## PyTorch Lightning Benefits

The use of PyTorch Lightning provides several advantages over plain PyTorch:

1. **Separation of concerns**: Model architecture is separate from training logic
2. **Built-in metrics tracking**: Easy integration with accuracy metrics
3. **Simplified device management**: Automatic handling of CPU/GPU placement
4. **Reduced boilerplate code**: Training loops and validation are handled automatically
5. **Hyperparameter logging**: Parameters are automatically logged

Sources: [pytorch-lightning_ipynb/mlp/mlp-basic.ipynb:300-375]()

---

# Page: CNN with PyTorch Lightning

# CNN with PyTorch Lightning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch-lightning_ipynb/cnn/cnn-basic.ipynb](pytorch-lightning_ipynb/cnn/cnn-basic.ipynb)
- [pytorch-lightning_ipynb/cnn/cnn-he-init.ipynb](pytorch-lightning_ipynb/cnn/cnn-he-init.ipynb)
- [pytorch-lightning_ipynb/cnn/cnn-lenet5-quickdraw.ipynb](pytorch-lightning_ipynb/cnn/cnn-lenet5-quickdraw.ipynb)
- [pytorch-lightning_ipynb/cnn/cnn-mobilenet-v2-cifar10-2.ipynb](pytorch-lightning_ipynb/cnn/cnn-mobilenet-v2-cifar10-2.ipynb)
- [pytorch-lightning_ipynb/cnn/cnn-mobilenet-v2-cifar10.ipynb](pytorch-lightning_ipynb/cnn/cnn-mobilenet-v2-cifar10.ipynb)
- [pytorch-lightning_ipynb/cnn/cnn-mobilenet-v3-large-cifar10.ipynb](pytorch-lightning_ipynb/cnn/cnn-mobilenet-v3-large-cifar10.ipynb)
- [pytorch-lightning_ipynb/cnn/cnn-mobilenet-v3-small-cifar10.ipynb](pytorch-lightning_ipynb/cnn/cnn-mobilenet-v3-small-cifar10.ipynb)
- [pytorch-lightning_ipynb/cnn/cnn-nin-cifar10.ipynb](pytorch-lightning_ipynb/cnn/cnn-nin-cifar10.ipynb)
- [pytorch-lightning_ipynb/cnn/cnn-vgg16-celeba.ipynb](pytorch-lightning_ipynb/cnn/cnn-vgg16-celeba.ipynb)
- [pytorch-lightning_ipynb/cnn/cnn-vgg16.ipynb](pytorch-lightning_ipynb/cnn/cnn-vgg16.ipynb)
- [pytorch-lightning_ipynb/cnn/cnn-vgg19.ipynb](pytorch-lightning_ipynb/cnn/cnn-vgg19.ipynb)

</details>



This page describes how to implement Convolutional Neural Networks (CNNs) using PyTorch Lightning. PyTorch Lightning provides a structured and standardized way to organize PyTorch code, making CNN implementations more readable, maintainable, and reproducible. This page covers the basic structure, implementation patterns, and examples of CNN models using PyTorch Lightning.

For more information about PyTorch Lightning models in general, see [PyTorch Lightning Models](#3).

## Overview

PyTorch Lightning helps abstract away boilerplate code when implementing neural networks, allowing developers to focus on the model architecture rather than training loops and device management. For CNNs specifically, PyTorch Lightning provides several advantages:

1. Separation of research code from engineering code
2. Automated handling of computational devices (CPU/GPU)
3. Built-in logging and checkpointing
4. Reproducible training

The implementation pattern involves creating a standard PyTorch model and then wrapping it in a `LightningModule` to leverage PyTorch Lightning's capabilities.

## Implementation Pattern

The typical flow for implementing a CNN with PyTorch Lightning follows this pattern:

```mermaid
flowchart TD
    A["Define PyTorch Model"] --> B["Wrap in LightningModule"]
    B --> C["Create DataLoaders"]
    C --> D["Configure Trainer"]
    D --> E["Train and Evaluate"]
    
    style A fill:#f5f5f5,stroke:#333,stroke-width:1px
    style B fill:#f5f5f5,stroke:#333,stroke-width:1px
    style C fill:#f5f5f5,stroke:#333,stroke-width:1px
    style D fill:#f5f5f5,stroke:#333,stroke-width:1px
    style E fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [pytorch-lightning_ipynb/cnn/cnn-basic.ipynb](), [pytorch-lightning_ipynb/cnn/cnn-he-init.ipynb]()

### PyTorch Model Definition

First, you define a standard PyTorch model using `nn.Module`:

```mermaid
classDiagram
    class PyTorchModel {
        +__init__(num_classes)
        +features: Sequential
        +output_layer: Linear
        +forward(x)
    }
    class nn.Module {
        +__init__()
        +forward()
    }
    PyTorchModel --|> nn.Module
```

The `PyTorchModel` class in the examples implements a basic CNN with convolutional layers, pooling layers, and a fully connected output layer.

Sources: [pytorch-lightning_ipynb/cnn/cnn-basic.ipynb:144-198](), [pytorch-lightning_ipynb/cnn/cnn-he-init.ipynb:148-209]()

### Lightning Module Wrapper

Next, the PyTorch model is wrapped in a `LightningModule`:

```mermaid
classDiagram
    class LightningModel {
        +__init__(model, learning_rate)
        +model: PyTorchModel
        +learning_rate: float
        +train_acc: Accuracy
        +valid_acc: Accuracy
        +test_acc: Accuracy
        +forward(x)
        +_shared_step(batch)
        +training_step(batch, batch_idx)
        +validation_step(batch, batch_idx)
        +test_step(batch, batch_idx)
        +configure_optimizers()
    }
    class pl.LightningModule {
        +__init__()
        +forward()
    }
    LightningModel --|> pl.LightningModule
```

The `LightningModel` handles training, validation, and testing procedures, as well as optimizer configuration.

Sources: [pytorch-lightning_ipynb/cnn/cnn-basic.ipynb:207-282](), [pytorch-lightning_ipynb/cnn/cnn-he-init.ipynb:212-294]()

## Key Components

### PyTorch Model Structure

A typical CNN structure in the examples includes:

1. Convolutional layers with ReLU activation
2. Pooling layers (MaxPooling)
3. Flattening operation
4. Fully connected output layer

For example, the basic CNN model in the repository has this structure:

```
Input (28x28x1) -> Conv2D -> ReLU -> MaxPool -> Conv2D -> ReLU -> MaxPool -> Flatten -> Linear
```

Sources: [pytorch-lightning_ipynb/cnn/cnn-basic.ipynb:144-198](), [pytorch-lightning_ipynb/cnn/cnn-he-init.ipynb:148-209]()

### LightningModule Implementation

The `LightningModule` implements several critical methods:

1. `__init__`: Sets up the model, hyperparameters, and metrics
2. `forward`: Defines the forward pass through the model
3. `_shared_step`: A common method for processing a batch in training, validation, and testing
4. `training_step`: Handles the training logic for each batch
5. `validation_step`: Handles the validation logic for each batch
6. `test_step`: Handles the test logic for each batch
7. `configure_optimizers`: Defines the optimizer for training

Sources: [pytorch-lightning_ipynb/cnn/cnn-basic.ipynb:207-282](), [pytorch-lightning_ipynb/cnn/cnn-he-init.ipynb:212-294]()

## Data Flow and Training Pipeline

The data flow in the CNN implementation with PyTorch Lightning can be visualized as:

```mermaid
flowchart LR
    A["DataLoader"] --> B["LightningModule"]
    B --> C["_shared_step()"]
    C --> D["loss, true_labels, predicted_labels"]
    D --> E1["training_step()"]
    D --> E2["validation_step()"]
    D --> E3["test_step()"]
    E1 --> F1["self.log()"]
    E2 --> F2["self.log()"]
    E3 --> F3["self.log()"]
    F1 & F2 & F3 --> G["Metrics & Logs"]
    
    style A fill:#f5f5f5,stroke:#333,stroke-width:1px
    style B fill:#f5f5f5,stroke:#333,stroke-width:1px
    style C fill:#f5f5f5,stroke:#333,stroke-width:1px
    style D fill:#f5f5f5,stroke:#333,stroke-width:1px
    style E1 fill:#f5f5f5,stroke:#333,stroke-width:1px
    style E2 fill:#f5f5f5,stroke:#333,stroke-width:1px
    style E3 fill:#f5f5f5,stroke:#333,stroke-width:1px
    style F1 fill:#f5f5f5,stroke:#333,stroke-width:1px
    style F2 fill:#f5f5f5,stroke:#333,stroke-width:1px
    style F3 fill:#f5f5f5,stroke:#333,stroke-width:1px
    style G fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [pytorch-lightning_ipynb/cnn/cnn-basic.ipynb:207-282](), [pytorch-lightning_ipynb/cnn/cnn-he-init.ipynb:212-294]()

## CNN Architectures and Weight Initialization

### Basic CNN

The repository includes a basic CNN architecture trained on the MNIST dataset, which follows a simple pattern of convolutional layers, activation functions, and pooling layers.

Sources: [pytorch-lightning_ipynb/cnn/cnn-basic.ipynb]()

### Weight Initialization with Kaiming He Method

The He initialization technique is implemented in the `cnn-he-init.ipynb` notebook. This initialization method is particularly beneficial for deep networks with ReLU activations:

```python
for m in self.modules():
    if isinstance(m, torch.nn.Conv2d):
        torch.nn.init.kaiming_normal_(m.weight.detach())
        m.bias.detach().zero_()
    elif isinstance(m, torch.nn.Linear):
        torch.nn.init.kaiming_normal_(m.weight.detach())
        m.bias.detach().zero_()
```

This initialization helps to address the vanishing/exploding gradient problem in deep networks.

Sources: [pytorch-lightning_ipynb/cnn/cnn-he-init.ipynb:196-203]()

## Advanced CNN Architectures

The repository also implements several advanced CNN architectures using PyTorch Lightning:

1. VGG16/VGG19: Deep convolutional networks with a uniform architecture of 3x3 convolutional layers stacked on top of each other.
2. MobileNetV2/V3: Efficient CNN architectures designed for mobile and edge devices.
3. Network in Network (NIN): A network that replaces conventional convolutional layers with multilayer perceptrons.

### Pre-trained Models from TorchVision

For established architectures like MobileNet and VGG, the implementations leverage PyTorch's Hub to load pre-trained models:

```python
pytorch_model = torch.hub.load(
    'pytorch/vision:v0.11.0',
    'mobilenet_v3_small',
    pretrained=False)

# Customize the classifier for the target dataset
pytorch_model.classifier[-1] = torch.nn.Linear(
    in_features=1024,  # as in the original output layer
    out_features=10)  # number of class labels in CIFAR-10
```

This approach allows for easy customization of pre-trained models for different datasets.

Sources: [pytorch-lightning_ipynb/cnn/cnn-mobilenet-v3-small-cifar10.ipynb:240-243](), [pytorch-lightning_ipynb/cnn/cnn-mobilenet-v3-small-cifar10.ipynb:289-291]()

## Data Handling

### Dataset and DataLoader Setup

The examples use PyTorch's `DataLoader` and `Dataset` classes to efficiently load and batch the data:

```python
train_dataset = datasets.MNIST(
    root="./data", train=True, transform=transforms.ToTensor(), download=True
)

train_loader = DataLoader(
    dataset=train_dataset,
    batch_size=BATCH_SIZE,
    num_workers=NUM_WORKERS,
    drop_last=True,
    shuffle=True,
)
```

Sources: [pytorch-lightning_ipynb/cnn/cnn-basic.ipynb:346-375](), [pytorch-lightning_ipynb/cnn/cnn-he-init.ipynb:353-394]()

## Training with PyTorch Lightning Trainer

The `Trainer` class in PyTorch Lightning handles the training loop, device management, and logging:

```mermaid
flowchart TD
    A["LightningModel"] --> B["pl.Trainer"]
    B --> C1["train(train_loader, val_loader)"]
    B --> C2["test(test_loader)"]
    C1 --> D1["Trained Model"]
    C2 --> D2["Test Results"]
    D1 --> E["Save Model"]
    
    style A fill:#f5f5f5,stroke:#333,stroke-width:1px
    style B fill:#f5f5f5,stroke:#333,stroke-width:1px
    style C1 fill:#f5f5f5,stroke:#333,stroke-width:1px
    style C2 fill:#f5f5f5,stroke:#333,stroke-width:1px
    style D1 fill:#f5f5f5,stroke:#333,stroke-width:1px
    style D2 fill:#f5f5f5,stroke:#333,stroke-width:1px
    style E fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: All notebook examples follow this pattern.

## Common Hyperparameters

The examples typically define several key hyperparameters:

| Hyperparameter | Description | Typical Values |
|----------------|-------------|----------------|
| BATCH_SIZE     | Number of samples processed before updating model | 128, 256 |
| NUM_EPOCHS     | Number of complete passes through the dataset | 20-150 |
| LEARNING_RATE  | Step size for optimizer | 0.001-0.01 |
| NUM_WORKERS    | Number of subprocesses for data loading | 4 |

Sources: [pytorch-lightning_ipynb/cnn/cnn-basic.ipynb:100-108](), [pytorch-lightning_ipynb/cnn/cnn-he-init.ipynb:100-109](), [pytorch-lightning_ipynb/cnn/cnn-mobilenet-v3-small-cifar10.ipynb:160-163]()

## Implementation Benefits

Using PyTorch Lightning for CNN implementation offers several benefits:

1. **Code Organization**: Clear separation between model definition and training logic
2. **Reproducibility**: Standardized training workflow
3. **Built-in Features**: Automatic logging, checkpointing, and device management
4. **Scalability**: Easy transition between different computing resources

## Conclusion

PyTorch Lightning provides a structured and efficient framework for implementing CNNs. By separating model definition from training logic, it enables researchers and developers to focus on model architecture while leveraging PyTorch Lightning's built-in capabilities for training, validation, and testing.

For more advanced CNN architectures with PyTorch Lightning, see [Advanced CNN Architectures](#3.3).

For training techniques with PyTorch Lightning, see [Training Techniques with Lightning](#3.4).

---

# Page: Advanced CNN Architectures

# Advanced CNN Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch-lightning_ipynb/cnn/cnn-allconv.ipynb](pytorch-lightning_ipynb/cnn/cnn-allconv.ipynb)
- [pytorch-lightning_ipynb/cnn/cnn-densenet121-cifar10.ipynb](pytorch-lightning_ipynb/cnn/cnn-densenet121-cifar10.ipynb)
- [pytorch-lightning_ipynb/cnn/cnn-densenet121-mnist.ipynb](pytorch-lightning_ipynb/cnn/cnn-densenet121-mnist.ipynb)
- [pytorch-lightning_ipynb/cnn/cnn-lenet5-quickdraw.ipynb](pytorch-lightning_ipynb/cnn/cnn-lenet5-quickdraw.ipynb)
- [pytorch-lightning_ipynb/cnn/cnn-mobilenet-v2-cifar10-2.ipynb](pytorch-lightning_ipynb/cnn/cnn-mobilenet-v2-cifar10-2.ipynb)
- [pytorch-lightning_ipynb/cnn/cnn-mobilenet-v2-cifar10.ipynb](pytorch-lightning_ipynb/cnn/cnn-mobilenet-v2-cifar10.ipynb)
- [pytorch-lightning_ipynb/cnn/cnn-mobilenet-v3-large-cifar10.ipynb](pytorch-lightning_ipynb/cnn/cnn-mobilenet-v3-large-cifar10.ipynb)
- [pytorch-lightning_ipynb/cnn/cnn-mobilenet-v3-small-cifar10.ipynb](pytorch-lightning_ipynb/cnn/cnn-mobilenet-v3-small-cifar10.ipynb)
- [pytorch-lightning_ipynb/cnn/cnn-nin-cifar10.ipynb](pytorch-lightning_ipynb/cnn/cnn-nin-cifar10.ipynb)
- [pytorch-lightning_ipynb/cnn/cnn-vgg16-celeba.ipynb](pytorch-lightning_ipynb/cnn/cnn-vgg16-celeba.ipynb)
- [pytorch-lightning_ipynb/cnn/cnn-vgg16.ipynb](pytorch-lightning_ipynb/cnn/cnn-vgg16.ipynb)
- [pytorch-lightning_ipynb/cnn/cnn-vgg19.ipynb](pytorch-lightning_ipynb/cnn/cnn-vgg19.ipynb)

</details>



This page documents the implementation of advanced convolutional neural network (CNN) architectures using PyTorch Lightning in the repository. These architectures represent more complex and specialized designs compared to basic CNN models covered in [CNN with PyTorch Lightning](#3.2). The implementations demonstrate how state-of-the-art CNN architectures can be efficiently implemented and trained using the PyTorch Lightning framework.

## Architecture Overview

The repository contains implementations of several advanced CNN architectures that have been influential in the development of computer vision:

- **DenseNet** - Architecture with dense connections between layers
- **MobileNet** - Lightweight architectures optimized for mobile and edge devices
- **VGG** - Deep networks with uniform architecture and 3×3 convolutions
- **All-Convolutional Networks** - Networks that replace pooling with strided convolutions
- **Network in Network (NiN)** - Utilizing 1×1 convolutions and global average pooling

```mermaid
graph TD
    subgraph "Advanced CNN Architectures"
        DenseNet["DenseNet121"]
        MobileNet["MobileNet Variants"]
        VGG["VGG Networks"]
        AllConv["All-Convolutional Networks"]
        NiN["Network in Network"]
    end
    
    MobileNet --> MobileNetV2["MobileNetV2"]
    MobileNet --> MobileNetV3S["MobileNetV3-Small"]
    MobileNet --> MobileNetV3L["MobileNetV3-Large"]
    
    VGG --> VGG16["VGG16"]
    VGG --> VGG19["VGG19"]
    
    style DenseNet stroke-width:2px
    style MobileNet stroke-width:2px
    style VGG stroke-width:2px
    style AllConv stroke-width:2px
    style NiN stroke-width:2px
```

Sources:
- pytorch-lightning_ipynb/cnn/cnn-densenet121-cifar10.ipynb
- pytorch-lightning_ipynb/cnn/cnn-mobilenet-v3-small-cifar10.ipynb 
- pytorch-lightning_ipynb/cnn/cnn-mobilenet-v3-large-cifar10.ipynb
- pytorch-lightning_ipynb/cnn/cnn-mobilenet-v2-cifar10.ipynb
- pytorch-lightning_ipynb/cnn/cnn-vgg16.ipynb
- pytorch-lightning_ipynb/cnn/cnn-vgg19.ipynb
- pytorch-lightning_ipynb/cnn/cnn-allconv.ipynb
- pytorch-lightning_ipynb/cnn/cnn-nin-cifar10.ipynb

## Implementation Pattern

All advanced CNN architectures in the repository follow a common implementation pattern:

```mermaid
flowchart LR
    subgraph "Implementation Pattern"
        A["PyTorch Model Definition"] --> B["LightningModule Wrapper"]
        B --> C["Training with Lightning Trainer"]
    end
    
    subgraph "PyTorch Model Options"
        D["Custom Implementation"]
        E["Torchvision Hub Model"]
    end
    
    D --> A
    E --> A
```

There are two approaches for the PyTorch model definition:

1. **Custom Implementation** - Full architecture implemented from scratch
   - Used for DenseNet, VGG, All-Conv, and NiN
   
2. **Torchvision Hub** - Leveraging pre-implemented models 
   - Used for MobileNet variants
   - Requires adjusting the classifier layer for the specific dataset

The LightningModule wrapper follows a consistent pattern across all implementations:

```python
# LightningModule that receives a PyTorch model as input
class LightningModel(pl.LightningModule):
    def __init__(self, model, learning_rate):
        super().__init__()
        self.learning_rate = learning_rate
        self.model = model  # The inherited PyTorch module
        # Save hyperparameters, set up metrics...
    
    def forward(self, x):
        return self.model(x)
    
    # Implement training, validation, testing steps and optimizer
```

Sources:
- pytorch-lightning_ipynb/cnn/cnn-densenet121-cifar10.ipynb:425-467
- pytorch-lightning_ipynb/cnn/cnn-mobilenet-v3-small-cifar10.ipynb:342-412
- pytorch-lightning_ipynb/cnn/cnn-vgg16.ipynb:303-367

## DenseNet Architecture

DenseNet (Densely Connected Convolutional Network) represents a significant architectural advancement where each layer is directly connected to every other layer in a feed-forward fashion.

### Core Concept

The key innovation in DenseNet is the dense connectivity pattern:

```mermaid
graph LR
    subgraph "DenseNet Block Structure"
        L1["Layer 1"] --> L2["Layer 2"]
        L1 --> L3["Layer 3"]
        L1 --> L4["Layer 4"]
        L2 --> L3
        L2 --> L4
        L3 --> L4
    end
    
    style L1 stroke-width:2px
    style L2 stroke-width:2px
    style L3 stroke-width:2px
    style L4 stroke-width:2px
```

Unlike ResNets that use element-wise addition for skip connections, DenseNets concatenate features:

- **ResNet**: `x₁ = H₁(x₀) + x₀` (addition)
- **DenseNet**: `x₁ = H₁([x₀, x₁, ..., xₗ₋₁])` (concatenation)

### Implementation Details

The DenseNet121 implementation consists of:

1. **Dense Block** - Multiple layers with dense connections
2. **Transition Layer** - Batch normalization, 1×1 convolution, and pooling to reduce feature map size
3. **Growth Rate** - Controls how many new features each layer contributes

```mermaid
graph TD
    subgraph "DenseNet121 Architecture"
        Input["Input Image"] --> Conv1["Initial Convolution"]
        Conv1 --> MaxPool["Max Pooling"]
        MaxPool --> DB1["Dense Block 1 (6 layers)"]
        DB1 --> T1["Transition Layer 1"]
        T1 --> DB2["Dense Block 2 (12 layers)"]
        DB2 --> T2["Transition Layer 2"]
        T2 --> DB3["Dense Block 3 (24 layers)"]
        DB3 --> T3["Transition Layer 3"]
        T3 --> DB4["Dense Block 4 (16 layers)"]
        DB4 --> BN["Batch Normalization"]
        BN --> ReLU["ReLU"]
        ReLU --> GlobalPool["Global Average Pooling"]
        GlobalPool --> FC["Fully Connected Layer"]
        FC --> Output["Output"]
    end
```

The implementation uses key components:

- `_DenseLayer`: Basic building block that receives concatenated features
- `_DenseBlock`: Contains multiple densely connected layers
- `_Transition`: Reduces feature map dimensions between dense blocks

Growth rate (typically 32) controls how many new features each layer contributes, while four dense blocks follow the configuration (6, 12, 24, 16) for DenseNet121.

Sources:
- pytorch-lightning_ipynb/cnn/cnn-densenet121-cifar10.ipynb:101-128
- pytorch-lightning_ipynb/cnn/cnn-densenet121-cifar10.ipynb:249-420
- pytorch-lightning_ipynb/cnn/cnn-densenet121-mnist.ipynb:69-88

## MobileNet Architecture

MobileNet architectures are designed for mobile and edge devices, optimizing for low computational cost while maintaining reasonable accuracy.

### MobileNet Variants

The repository includes three variants:

1. **MobileNetV2** - Introduces inverted residuals and linear bottlenecks
2. **MobileNetV3-Small** - Optimized for very constrained environments
3. **MobileNetV3-Large** - Better accuracy while still efficient

### Implementation Approach

Unlike the other architectures which are implemented from scratch, MobileNet implementations leverage the Torchvision model hub:

```python
# Load pre-implemented model from Torchvision
pytorch_model = torch.hub.load(
    'pytorch/vision:v0.11.0',
    'mobilenet_v3_small',  # or 'mobilenet_v3_large' or 'mobilenet_v2'
    pretrained=False)

# Adapt the classifier for the target dataset (CIFAR-10)
pytorch_model.classifier[-1] = torch.nn.Linear(
    in_features=1024,  # 1280 for v2 and v3-large
    out_features=10)  # number of classes in CIFAR-10
```

The implementation demonstrates how to effectively reuse pre-built models and adapt them to specific datasets by replacing the classifier head.

```mermaid
graph TD
    subgraph "MobileNet Implementation"
        direction LR
        A["Torchvision Hub Model"] --> B["Replace Classifier Layer"]
        B --> C["Wrap in LightningModule"]
        C --> D["Train with Lightning Trainer"]
    end
    
    subgraph "MobileNet Variants"
        V2["MobileNetV2"]
        V3S["MobileNetV3-Small"]
        V3L["MobileNetV3-Large"]
    end
    
    V2 -.-> A
    V3S -.-> A
    V3L -.-> A
```

Sources:
- pytorch-lightning_ipynb/cnn/cnn-mobilenet-v3-small-cifar10.ipynb:240-244
- pytorch-lightning_ipynb/cnn/cnn-mobilenet-v3-small-cifar10.ipynb:289-291
- pytorch-lightning_ipynb/cnn/cnn-mobilenet-v3-large-cifar10.ipynb:240-243
- pytorch-lightning_ipynb/cnn/cnn-mobilenet-v2-cifar10.ipynb:134-137

## VGG Networks

VGG networks represent a significant architectural approach that emphasizes simplicity and depth, using only 3×3 convolutional filters throughout the network.

### Architecture Details

The repository implements both VGG16 and VGG19 variants, which differ in the number of convolutional layers:

```mermaid
graph TD
    subgraph "VGG Architecture"
        Input["Input"] --> B1["Block 1: 2×Conv(64)"]
        B1 --> MP1["MaxPool"]
        MP1 --> B2["Block 2: 2×Conv(128)"]
        B2 --> MP2["MaxPool"]
        MP2 --> B3["Block 3: Conv Stack"]
        B3 --> MP3["MaxPool"]
        MP3 --> B4["Block 4: Conv Stack"]
        B4 --> MP4["MaxPool"]
        MP4 --> B5["Block 5: Conv Stack"]
        B5 --> MP5["MaxPool"]
        MP5 --> FC1["FC(4096)"]
        FC1 --> FC2["FC(4096)"]
        FC2 --> FC3["FC(num_classes)"]
    end
    
    subgraph "Block 3 Differences"
        VGG16B3["VGG16: 3×Conv(256)"]
        VGG19B3["VGG19: 4×Conv(256)"]
    end
    
    subgraph "Block 4 Differences"
        VGG16B4["VGG16: 3×Conv(512)"]
        VGG19B4["VGG19: 4×Conv(512)"]
    end
    
    subgraph "Block 5 Differences"
        VGG16B5["VGG16: 3×Conv(512)"]
        VGG19B5["VGG19: 4×Conv(512)"]
    end
    
    B3 -.-> VGG16B3
    B3 -.-> VGG19B3
    
    B4 -.-> VGG16B4
    B4 -.-> VGG19B4
    
    B5 -.-> VGG16B5
    B5 -.-> VGG19B5
```

### Implementation Details

The VGG implementation in the repository follows a block-based approach, with each block consisting of:
1. A stack of convolutional layers with 3×3 filters
2. ReLU activations after each convolution
3. A max pooling layer at the end of the block

The classifier consists of three fully connected layers with dropout for regularization.

```python
self.classifier = nn.Sequential(
    nn.Linear(512, 4096),
    nn.ReLU(True),
    nn.Dropout(p=0.5),
    nn.Linear(4096, 4096),
    nn.ReLU(True),
    nn.Dropout(p=0.5),
    nn.Linear(4096, num_classes),
)
```

Sources:
- pytorch-lightning_ipynb/cnn/cnn-vgg16.ipynb:53-56
- pytorch-lightning_ipynb/cnn/cnn-vgg16.ipynb:124-285
- pytorch-lightning_ipynb/cnn/cnn-vgg19.ipynb:53-56
- pytorch-lightning_ipynb/cnn/cnn-vgg19.ipynb:134-309

## All-Convolutional Networks

The All-Convolutional Network represents an architectural approach that replaces traditional pooling operations with strided convolutions.

### Core Concept

The main idea is to use only convolutional layers throughout the network, eliminating the need for pooling layers:

1. **Regular convolution layers** with stride 1 for feature extraction
2. **Strided convolution layers** with stride 2 for downsampling (replacing pooling)

```mermaid
graph LR
    subgraph "Traditional CNN Pattern"
        Conv1["Conv (s=1)"] --> ReLU1["ReLU"] 
        ReLU1 --> Pool["MaxPool (s=2)"]
    end
    
    subgraph "All-Conv Pattern"
        Conv2["Conv (s=1)"] --> ReLU2["ReLU"]
        ReLU2 --> StridedConv["Conv (s=2)"]
        StridedConv --> ReLU3["ReLU"]
    end
```

### Implementation Details

The All-Convolutional Network implementation in the repository uses a pattern of alternating:

1. Feature extraction layers with stride 1
2. Downsampling layers with stride 2

The network architecture includes:

```python
self.features = torch.nn.Sequential(
    # 28x28x1 => 28x28x4
    torch.nn.Conv2d(in_channels=1, out_channels=4, kernel_size=(3, 3),
                    stride=(1, 1), padding=1),  
    torch.nn.ReLU(),
    
    # 28x28x4 => 14x14x4 (downsampling with stride 2)
    torch.nn.Conv2d(in_channels=4, out_channels=4, kernel_size=(3, 3),
                    stride=(2, 2), padding=1),
    torch.nn.ReLU(),
    
    # Continues with more convolutional layers...
)
```

The implementation uses strided convolutions (stride=2) to perform downsampling instead of pooling operations, while maintaining spatial dimensions with appropriate padding.

Sources:
- pytorch-lightning_ipynb/cnn/cnn-allconv.ipynb:228-304
- pytorch-lightning_ipynb/cnn/cnn-allconv.ipynb:101-107

## Network in Network (NiN)

Network in Network (NiN) introduces the concept of using 1×1 convolutions (MLPConv) to enhance local feature extraction and global average pooling to replace fully connected layers.

### Core Concept

The key innovations in Network in Network are:

1. **1×1 Convolutions** - Add non-linearity to feature maps without changing dimensions
2. **Global Average Pooling** - Replaces fully connected layers for classification

```mermaid
graph TD
    subgraph "Network in Network Block"
        direction TB
        Conv["Conv (e.g., 5×5)"] --> Conv1x1_1["1×1 Conv"]
        Conv1x1_1 --> Conv1x1_2["1×1 Conv"]
    end
    
    subgraph "Classification Approach"
        Features["Feature Maps"] --> GAP["Global Average Pooling"]
        GAP --> Output["Output (classes)"]
    end
```

### Implementation Details

The NiN implementation in the repository uses a sequence of blocks, each containing:

1. A standard convolutional layer
2. Two 1×1 convolutional layers for increased model capacity

```python
self.classifier = nn.Sequential(
    # First block
    nn.Conv2d(3, 192, kernel_size=5, stride=1, padding=2),
    nn.ReLU(inplace=True),
    nn.Conv2d(192, 160, kernel_size=1, stride=1, padding=0),  # 1×1 conv
    nn.ReLU(inplace=True),
    nn.Conv2d(160, 96, kernel_size=1, stride=1, padding=0),   # 1×1 conv
    nn.ReLU(inplace=True),
    nn.MaxPool2d(kernel_size=3, stride=2, padding=1),
    nn.Dropout(0.5),
    
    # Additional blocks with same pattern...
)
```

The final classification is done using 1×1 convolutions followed by global average pooling, eliminating the need for large fully connected layers and reducing the risk of overfitting.

Sources:
- pytorch-lightning_ipynb/cnn/cnn-nin-cifar10.ipynb:132-159
- pytorch-lightning_ipynb/cnn/cnn-nin-cifar10.ipynb:62-66

## Integration with PyTorch Lightning

All advanced CNN architectures in the repository leverage PyTorch Lightning for improved training workflow.

```mermaid
graph TD
    subgraph "PyTorch Lightning Integration"
        PyTorchModel["PyTorch Model"] --> LightningModule["LightningModule Wrapper"]
        LightningModule --> Trainer["Lightning Trainer"]
        
        subgraph "Lightning Benefits"
            TB["Automatic Tensorboard Logging"]
            DH["Device Handling (CPU/GPU)"]
            Metrics["Metrics Calculation"]
            Checkpointing["Model Checkpointing"]
        end
        
        Trainer --> TB
        Trainer --> DH
        Trainer --> Metrics
        Trainer --> Checkpointing
    end
```

The Lightning integration provides several benefits:

1. **Consistent training loop** - Standardized approach across all models
2. **Automatic device handling** - Seamless CPU/GPU switching
3. **Progress tracking** - Built-in logging and metrics calculation
4. **Production readiness** - Checkpointing and easy deployment

The LightningModule wrapper follows the same pattern for all architectures:

```python
class LightningModel(pl.LightningModule):
    def __init__(self, model, learning_rate):
        # Initialize with PyTorch model and hyperparameters
    
    def _shared_step(self, batch):
        # Common logic for training, validation, and testing
    
    def training_step(self, batch, batch_idx):
        # Forward pass, loss calculation, metrics for training
    
    def validation_step(self, batch, batch_idx):
        # Validation metrics
    
    def test_step(self, batch, batch_idx):
        # Testing metrics
    
    def configure_optimizers(self):
        # Define optimizer and learning rate
```

Sources:
- pytorch-lightning_ipynb/cnn/cnn-densenet121-cifar10.ipynb:425-467
- pytorch-lightning_ipynb/cnn/cnn-mobilenet-v3-small-cifar10.ipynb:342-412
- pytorch-lightning_ipynb/cnn/cnn-vgg16.ipynb:303-367
- pytorch-lightning_ipynb/cnn/cnn-allconv.ipynb:342-412

## Comparison of Architectures

| Architecture | Parameters | Primary Innovations | Implementation Approach |
|--------------|------------|---------------------|-------------------------|
| DenseNet121  | ~7M        | Dense connections between layers, feature reuse | Custom implementation |
| MobileNetV2  | ~3.5M      | Inverted residuals, linear bottlenecks | Torchvision Hub |
| MobileNetV3-Small | ~2.5M | Optimized for mobile with squeeze-excite | Torchvision Hub |
| MobileNetV3-Large | ~5.4M | Balanced mobile architecture | Torchvision Hub |
| VGG16        | ~138M      | Deep network with uniform 3×3 filters | Custom implementation |
| VGG19        | ~143M      | Additional convolutional layers | Custom implementation |
| All-Conv     | Variable   | Strided convolutions replace pooling | Custom implementation |
| NiN          | ~1M        | 1×1 convolutions, global average pooling | Custom implementation |

Each architecture makes different trade-offs between model size, computational complexity, and accuracy. The repository provides implementations that can be used as reference points for selecting appropriate architectures for different applications.

Sources:
- All implementation files

## Usage Guidelines

When choosing which architecture to use, consider:

1. **DenseNet** - Good for tasks requiring detailed feature extraction with reasonable parameter efficiency
2. **MobileNet** - Ideal for deployment on resource-constrained devices
3. **VGG** - Simple architecture but large parameter count, useful as a baseline
4. **All-Conv/NiN** - Demonstrate architectural concepts that influenced later networks

All implementations follow a consistent pattern for dataset handling, training, and evaluation, making it straightforward to compare performance across architectures.

---

# Page: Training Techniques with Lightning

# Training Techniques with Lightning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch-lightning_ipynb/kfold/baseline-light-cnn-mnist.ipynb](pytorch-lightning_ipynb/kfold/baseline-light-cnn-mnist.ipynb)
- [pytorch-lightning_ipynb/kfold/kfold-light-cnn-mnist.ipynb](pytorch-lightning_ipynb/kfold/kfold-light-cnn-mnist.ipynb)
- [pytorch_ipynb/kfold/baseline-cnn-mnist.ipynb](pytorch_ipynb/kfold/baseline-cnn-mnist.ipynb)
- [pytorch_ipynb/ordinal/polat2022_cement.ipynb](pytorch_ipynb/ordinal/polat2022_cement.ipynb)
- [templates/pytorch_lightning/submit_command.sh](templates/pytorch_lightning/submit_command.sh)
- [templates/pytorch_lightning/template_classification_basic.ipynb](templates/pytorch_lightning/template_classification_basic.ipynb)
- [templates/pytorch_lightning/tune_classification_basic.py](templates/pytorch_lightning/tune_classification_basic.py)

</details>



This wiki page documents various techniques and methodologies for training deep learning models using PyTorch Lightning. PyTorch Lightning is a lightweight PyTorch wrapper that organizes PyTorch code, decoupling the research from the engineering, making models more reproducible while preserving the flexibility of PyTorch.

For information about model implementation details with Lightning, see [PyTorch Lightning Models](#3).

## Overview of Lightning Training Workflow

PyTorch Lightning streamlines the training process by providing a structured framework that handles many engineering aspects automatically, allowing researchers to focus on the model itself. Here's a high-level overview of the training workflow in Lightning:

```mermaid
flowchart TB
    LM["LightningModule"]
    DM["DataModule"]
    TR["Trainer"]
    CB["Callbacks"]
    LG["Loggers"]
    
    DM -->|"train_dataloader()\nval_dataloader()\ntest_dataloader()"| TR
    LM -->|"training_step()\nvalidation_step()\ntest_step()"| TR
    CB -->|"on_train_start()\non_epoch_end()\netc."| TR
    LG -->|"log metrics"| TR
    
    TR -->|"fit()\nvalidate()\ntest()"| OUTPUT["Trained Model"]
```

Sources: [templates/pytorch_lightning/tune_classification_basic.py], [pytorch-lightning_ipynb/kfold/kfold-light-cnn-mnist.ipynb]

## Components of Lightning Training

### LightningModule

The `LightningModule` encapsulates your PyTorch model and defines the training, validation, and testing procedures. It abstracts away boilerplate code while giving you full control over the core aspects of your model.

```mermaid
classDiagram
    class LightningModel {
        +model: PyTorch model
        +learning_rate: float
        +train_acc: metric
        +valid_acc: metric
        +test_acc: metric
        +forward(x)
        +training_step(batch, batch_idx)
        +validation_step(batch, batch_idx)
        +test_step(batch, batch_idx)
        +configure_optimizers()
    }
```

A typical implementation includes:

```python
class LightningModel(pl.LightningModule):
    def __init__(self, model, learning_rate):
        super().__init__()
        self.learning_rate = learning_rate
        self.model = model
        self.save_hyperparameters(ignore=["model"])
        self.train_acc = torchmetrics.Accuracy()
        self.valid_acc = torchmetrics.Accuracy()
        self.test_acc = torchmetrics.Accuracy()
    
    def forward(self, x):
        return self.model(x)
    
    def _shared_step(self, batch):
        features, true_labels = batch
        logits = self(features)
        loss = torch.nn.functional.cross_entropy(logits, true_labels)
        predicted_labels = torch.argmax(logits, dim=1)
        return loss, true_labels, predicted_labels
    
    def training_step(self, batch, batch_idx):
        loss, true_labels, predicted_labels = self._shared_step(batch)
        self.log("train_loss", loss)
        self.train_acc(predicted_labels, true_labels)
        self.log("train_acc", self.train_acc, on_epoch=True, on_step=False)
        return loss
    
    def validation_step(self, batch, batch_idx):
        loss, true_labels, predicted_labels = self._shared_step(batch)
        self.log("valid_loss", loss)
        self.valid_acc(predicted_labels, true_labels)
        self.log("valid_acc", self.valid_acc, on_epoch=True, on_step=False)
    
    def test_step(self, batch, batch_idx):
        loss, true_labels, predicted_labels = self._shared_step(batch)
        self.test_acc(predicted_labels, true_labels)
        self.log("test_acc", self.test_acc, on_epoch=True, on_step=False)
    
    def configure_optimizers(self):
        optimizer = torch.optim.Adam(self.parameters(), lr=self.learning_rate)
        return optimizer
```

Sources: [templates/pytorch_lightning/tune_classification_basic.py:76-146]

### DataModule

The `DataModule` encapsulates the data processing, splitting, and loading logic. It ensures consistent data handling across training, validation, and testing phases.

```mermaid
classDiagram
    class DataModule {
        +data_path: string
        +prepare_data()
        +setup(stage)
        +train_dataloader()
        +val_dataloader()
        +test_dataloader()
    }
```

A typical implementation:

```python
class DataModule(pl.LightningDataModule):
    def __init__(self, data_path="./"):
        super().__init__()
        self.data_path = data_path
    
    def prepare_data(self):
        # Download data if needed
        datasets.MNIST(root=self.data_path, download=True)
    
    def setup(self, stage=None):
        # Setup train/val/test splits
        train = datasets.MNIST(
            root=self.data_path,
            train=True,
            transform=transforms.ToTensor(),
            download=False,
        )
        self.test = datasets.MNIST(
            root=self.data_path,
            train=False,
            transform=transforms.ToTensor(),
            download=False,
        )
        self.train, self.valid = random_split(train, lengths=[55000, 5000])
    
    def train_dataloader(self):
        return DataLoader(
            dataset=self.train,
            batch_size=BATCH_SIZE,
            drop_last=True,
            shuffle=True,
            num_workers=NUM_WORKERS,
        )
    
    def val_dataloader(self):
        return DataLoader(
            dataset=self.valid,
            batch_size=BATCH_SIZE,
            drop_last=False,
            shuffle=False,
            num_workers=NUM_WORKERS,
        )
    
    def test_dataloader(self):
        return DataLoader(
            dataset=self.test,
            batch_size=BATCH_SIZE,
            drop_last=False,
            shuffle=False,
            num_workers=NUM_WORKERS,
        )
```

Sources: [templates/pytorch_lightning/tune_classification_basic.py:154-210]

### Trainer

The `Trainer` is the central component that coordinates the training process. It handles the training loop, validation, checkpointing, early stopping, and more.

```mermaid
flowchart TB
    subgraph Trainer
        fit["fit(model, datamodule)"]
        validate["validate(model, datamodule)"]
        test["test(model, datamodule)"]
        predict["predict(model, datamodule)"]
    end
    
    fit --> validate
    validate --> test
    test --> predict
```

Setting up a trainer:

```python
callbacks = [
    ModelCheckpoint(save_top_k=1, mode="max", monitor="valid_acc")
]
logger = CSVLogger(save_dir="logs/", name="my-model")

trainer = pl.Trainer(
    max_epochs=NUM_EPOCHS,
    callbacks=callbacks,
    progress_bar_refresh_rate=50,
    accelerator="auto",  # Uses GPUs or TPUs if available
    devices="auto",      # Uses all available GPUs/TPUs if applicable
    logger=logger,
    deterministic=True,
    log_every_n_steps=10,
)
```

Sources: [templates/pytorch_lightning/tune_classification_basic.py:221-238]

## Basic Training Pipeline

The basic training pipeline in PyTorch Lightning involves:
1. Creating a PyTorch model
2. Wrapping it in a LightningModule
3. Preparing the data with a DataModule
4. Setting up the Trainer with callbacks and loggers
5. Calling trainer.fit()

```mermaid
flowchart LR
    PyModel["PyTorch Model"]
    LM["LightningModule"]
    DM["DataModule"]
    TR["Trainer"]
    
    PyModel -->|"Wrapped in"| LM
    LM -->|"Passed to"| TR
    DM -->|"Passed to"| TR
    TR -->|"trainer.fit(model, datamodule)"| TRAINED["Trained Model"]
```

Example implementation:

```python
# 1. Create PyTorch model
pytorch_model = PyTorchModel(input_size=28 * 28, hidden_units=(128, 256), num_classes=10)

# 2. Wrap in LightningModule
lightning_model = LightningModel(pytorch_model, learning_rate=LEARNING_RATE)

# 3. Prepare data
data_module = DataModule(data_path="./data")

# 4. Setup trainer
callbacks = [ModelCheckpoint(save_top_k=1, mode="max", monitor="valid_acc")]
logger = CSVLogger(save_dir="logs/", name="my-model")
trainer = pl.Trainer(max_epochs=NUM_EPOCHS, callbacks=callbacks, logger=logger)

# 5. Train the model
trainer.fit(model=lightning_model, datamodule=data_module)

# 6. Test the model
trainer.test(model=lightning_model, datamodule=data_module, ckpt_path="best")
```

Sources: [templates/pytorch_lightning/tune_classification_basic.py:217-250]

## K-Fold Cross-Validation

K-Fold Cross-Validation splits the dataset into K partitions, training K models, each using K-1 partitions for training and 1 for validation. This technique provides more robust evaluation metrics, especially for smaller datasets.

```mermaid
flowchart TB
    Dataset["Full Dataset"] --> S1["Split 1"]
    Dataset --> S2["Split 2"]
    Dataset --> S3["Split 3"]
    Dataset --> S4["Split 4"]
    Dataset --> S5["Split 5"]
    
    subgraph Fold1["Fold 1"]
        S2_1["Split 2"] --> T1["Training"]
        S3_1["Split 3"] --> T1
        S4_1["Split 4"] --> T1
        S5_1["Split 5"] --> T1
        S1 --> V1["Validation"]
    end
    
    subgraph Fold2["Fold 2"]
        S1_2["Split 1"] --> T2["Training"]
        S3_2["Split 3"] --> T2
        S4_2["Split 4"] --> T2
        S5_2["Split 5"] --> T2
        S2 --> V2["Validation"]
    end
    
    subgraph Fold3["Fold 3 (and so on...)"]
        DOT["..."]
    end
```

PyTorch Lightning can be combined with the `pl_cross` library to implement K-Fold Cross-Validation:

```python
# Install pl_cross
# !pip install pl_cross

# Import necessary libraries
from pl_cross.loaders import KFold

# Setup the k-fold cross validation
k_fold = KFold(
    n_splits=5,
    shuffle=True,
    random_seed=1
)

# Initialize your LightningModule and DataModule
model = LightningModel(...)
data_module = DataModule(...)

# Setup trainer
trainer = pl.Trainer(...)

# Run k-fold cross validation
results = k_fold.fit(trainer, model, datamodule=data_module)

# Average the results from all folds
avg_acc = sum([r['valid_acc'] for r in results]) / len(results)
print(f"Average validation accuracy: {avg_acc:.4f}")
```

Sources: [pytorch-lightning_ipynb/kfold/kfold-light-cnn-mnist.ipynb]

## Hyperparameter Tuning

Hyperparameter tuning involves systematically searching through different hyperparameter combinations to find the best performing model. Lightning can be integrated with various hyperparameter tuning libraries or simple grid search approaches.

```mermaid
flowchart TB
    HP["Hyperparameter Space"] --> GS["Grid Search"]
    HP --> RS["Random Search"]
    HP --> BO["Bayesian Optimization"]
    
    GS --> Trials["Multiple Training Trials"]
    RS --> Trials
    BO --> Trials
    
    Trials --> Results["Performance Results"]
    Results --> BestModel["Best Model"]
```

Example using command-line arguments for a grid search:

```bash
grid run \
--instance_type 2_m60_8gb \
--framework lightning \
--gpus 2 \
tune_classification_basic.py \
--learning_rate "[0.0001, 0.0005, 0.001, 0.005, 0.01, 0.05]" \
--batch_size "[64, 128, 256]" \
--epochs 20
```

Sources: [templates/pytorch_lightning/submit_command.sh]

Within the Python script, you would parse these arguments:

```python
parser = argparse.ArgumentParser()
parser.add_argument("--batch_size", type=int, default=256, help="Batch size.")
parser.add_argument("--epochs", type=int, default=10, help="Num. of epochs.")
parser.add_argument("--learning_rate", type=float, default=0.005, help="Learning rate.")
args = parser.parse_args()

BATCH_SIZE = args.batch_size
NUM_EPOCHS = args.epochs
LEARNING_RATE = args.learning_rate
```

Sources: [templates/pytorch_lightning/tune_classification_basic.py:28-39]

## Special Training Techniques

### Ordinal Regression

Ordinal regression is a type of regression analysis used when the dependent variable is ordinal (categories with a meaningful order). This is implemented using specialized loss functions such as the Class Distance Weighted Cross-Entropy Loss.

```mermaid
flowchart LR
    Input["Input Features"] --> Model["Neural Network"]
    Model --> Logits["Output Logits"]
    Logits --> Loss["CDWCE Loss"]
    TrueLabels["True Ordinal Labels"] --> Loss
    Loss --> Backprop["Backpropagation"]
    Backprop --> Model
```

Implementing the Class Distance Weighted Cross-Entropy Loss:

```python
def cdw_ce_loss(logits, targets, power=5, reduction="mean"):
    probas = torch.softmax(logits, dim=1)
    labels = torch.arange(probas.shape[1]).repeat(probas.shape[0], 1)
    loss = (-torch.log(1-probas) * torch.abs(labels - targets.reshape(probas.shape[0], 1))**power).sum(dim=1)
        
    if reduction == "none":
        return loss
    elif reduction == "sum":
        return loss.sum()
    elif reduction == "mean":
        return loss.mean()    
    else:
        raise ValueError("reduction must be 'none', 'sum', or 'mean'")
```

Sources: [pytorch_ipynb/ordinal/polat2022_cement.ipynb:451-467]

## Best Practices for Lightning Training

### Deterministic Training

To ensure reproducibility, set random seeds and use deterministic backends:

```python
# Set random seed
torch.manual_seed(1)

# Use deterministic algorithms
if torch.cuda.is_available():
    torch.backends.cudnn.deterministic = True

# Set deterministic flag in Trainer
trainer = pl.Trainer(
    deterministic=True,
    # other parameters...
)
```

Sources: [templates/pytorch_lightning/tune_classification_basic.py:226-237]

### Checkpointing

Save the best model based on validation metrics:

```python
callbacks = [
    ModelCheckpoint(
        save_top_k=1,           # Save only the best model
        mode="max",             # Higher is better for the monitored metric
        monitor="valid_acc",    # Metric to monitor
        filename="best-model-{epoch:02d}-{valid_acc:.4f}"
    )
]
```

Sources: [templates/pytorch_lightning/tune_classification_basic.py:221-223]

### Hardware Acceleration

Lightning automatically uses available hardware:

```python
trainer = pl.Trainer(
    accelerator="auto",  # Automatically use GPUs or TPUs if available
    devices="auto",      # Use all available devices
    # other parameters...
)
```

Sources: [templates/pytorch_lightning/tune_classification_basic.py:232-234]

### Logging

Track metrics and model performance:

```python
logger = CSVLogger(save_dir="logs/", name="my-model")
trainer = pl.Trainer(
    logger=logger,
    log_every_n_steps=10,
    # other parameters...
)
```

Sources: [templates/pytorch_lightning/tune_classification_basic.py:224, 235-236]

## From Pure PyTorch to PyTorch Lightning

This diagram illustrates the transition from pure PyTorch code to PyTorch Lightning:

```mermaid
flowchart LR
    subgraph PyTorch
        PTM["Model Definition"]
        TL["Training Loop"]
        VL["Validation Loop"]
        TE["Test Evaluation"]
        DP["Data Processing"]
    end
    
    subgraph PyTorch Lightning
        LM["LightningModule\n- forward()\n- training_step()\n- validation_step()\n- test_step()\n- configure_optimizers()"]
        DM["DataModule\n- prepare_data()\n- setup()\n- train_dataloader()\n- val_dataloader()\n- test_dataloader()"]
        TR["Trainer\n- fit()\n- validate()\n- test()\n- predict()"]
    end
    
    PTM --> LM
    TL --> LM
    VL --> LM
    TE --> LM
    DP --> DM
    LM --> TR
    DM --> TR
```

Sources: [templates/pytorch_lightning/tune_classification_basic.py], [pytorch-lightning_ipynb/kfold/kfold-light-cnn-mnist.ipynb]

By following the training techniques outlined in this page, you can leverage PyTorch Lightning to build more maintainable, reproducible, and efficient deep learning models.

---

# Page: Transformer Models

# Transformer Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [pytorch-lightning_ipynb/transformer/distilbert-finetune-last-layers.ipynb](pytorch-lightning_ipynb/transformer/distilbert-finetune-last-layers.ipynb)
- [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii.ipynb](pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii.ipynb)
- [pytorch-lightning_ipynb/transformer/figures/finetuning-i.png](pytorch-lightning_ipynb/transformer/figures/finetuning-i.png)
- [pytorch-lightning_ipynb/transformer/figures/finetuning-ii.png](pytorch-lightning_ipynb/transformer/figures/finetuning-ii.png)
- [pytorch_ipynb/transformer/1_distilbert-as-feature-extractor.ipynb](pytorch_ipynb/transformer/1_distilbert-as-feature-extractor.ipynb)
- [pytorch_ipynb/transformer/distilbert-hf-finetuning.ipynb](pytorch_ipynb/transformer/distilbert-hf-finetuning.ipynb)
- [pytorch_ipynb/transformer/distilbert-v0.ipynb](pytorch_ipynb/transformer/distilbert-v0.ipynb)
- [pytorch_ipynb/transformer/figures/feature-extractor.jpeg](pytorch_ipynb/transformer/figures/feature-extractor.jpeg)
- [pytorch_ipynb/transformer/figures/finetuning-ii.png](pytorch_ipynb/transformer/figures/finetuning-ii.png)

</details>



This page provides an overview of the transformer-based models implemented in the deeplearning-models repository, focusing primarily on DistilBERT implementations. The page covers two main approaches: using transformers as feature extractors and fine-tuning transformer models for specific tasks. For general model training techniques and evaluations, see [Training and Evaluation](#5).

## 1. Overview of Transformer Implementations

The repository contains several implementations of transformer models, primarily focused on DistilBERT (a distilled version of BERT), which is used for natural language processing tasks. The implementations showcase different approaches to leveraging pre-trained transformer models:

1. **Feature Extraction**: Using a pre-trained transformer to extract features (embeddings) that can be fed into traditional machine learning models
2. **Fine-tuning**: Adapting the pre-trained transformer to specific downstream tasks by training some or all of the model parameters

These implementations are available in both PyTorch and PyTorch Lightning, with the latter providing a more structured approach to model training.

### Transformer Model Structure

```mermaid
graph TD
    subgraph "Transformer Model Architecture"
        A["Input Text"] --> B["Tokenizer"]
        B --> C["Token Embeddings"]
        C --> D["Transformer Layers"]
        D --> E["CLS Token Output"]
        
        subgraph "Feature Extraction Path"
            E --> F1["Feature Vector"]
            F1 --> G1["Traditional ML Classifier"]
            G1 --> H1["Classification Result"]
        end
        
        subgraph "Fine-tuning Path"
            E --> F2["Pre-classifier Layer"]
            F2 --> G2["Classifier Head"]
            G2 --> H2["Classification Result"]
        end
    end
```

Sources:
- [pytorch_ipynb/transformer/1_distilbert-as-feature-extractor.ipynb:15-19]()
- [pytorch-lightning_ipynb/transformer/distilbert-finetune-last-layers.ipynb:15-19]()
- [pytorch_ipynb/transformer/distilbert-hf-finetuning.ipynb:15-17]()

## 2. DistilBERT as a Feature Extractor

This approach uses a pre-trained DistilBERT model to extract fixed feature representations (embeddings) from text, which are then fed to traditional machine learning classifiers.

### Feature Extraction Workflow

```mermaid
sequenceDiagram
    participant Input as "Input Text"
    participant Tokenizer as "DistilBERT Tokenizer"
    participant Model as "DistilBERT Model"
    participant Extract as "Feature Extraction (CLS Token)"
    participant Classifier as "ML Classifier (Random Forest/Logistic Regression)"
    
    Input->>Tokenizer: Raw text
    Tokenizer->>Model: input_ids, attention_mask
    Model->>Extract: last_hidden_state
    Extract->>Classifier: CLS token embeddings (768-dim)
    Classifier->>Classifier: Train on embeddings
    Classifier-->>Input: Prediction on new text
```

Sources:
- [pytorch_ipynb/transformer/1_distilbert-as-feature-extractor.ipynb:15-19]()
- [pytorch_ipynb/transformer/1_distilbert-as-feature-extractor.ipynb:752-761]()
- [pytorch_ipynb/transformer/1_distilbert-as-feature-extractor.ipynb:849-854]()

### Implementation Details

The feature extraction process involves the following steps:

1. **Data Loading and Preparation**: The IMDB movie review dataset is loaded, which consists of 50k movie reviews with sentiment labels (0: negative, 1: positive).

2. **Tokenization**: Text is tokenized using the DistilBERT tokenizer from Hugging Face.
   ```python
   tokenizer = AutoTokenizer.from_pretrained("distilbert-base-uncased")
   ```

3. **Model Initialization**: A pre-trained DistilBERT model is loaded without the classification head.
   ```python
   model = AutoModel.from_pretrained("distilbert-base-uncased")
   ```

4. **Feature Extraction**: The model is used to extract features from the text. Specifically, the [CLS] token output (first token) is extracted from the last hidden state as a fixed-length representation of the text.
   ```python
   # Extract CLS token (first token) as the document representation
   cls_token_output = test_output.last_hidden_state[:, 0]
   ```

5. **Traditional ML Classifiers**: The extracted features are used to train traditional machine learning models, such as Random Forest or Logistic Regression.

### Results and Performance

The feature extraction approach shows good performance for sentiment classification:

| Model | Training Accuracy | Validation Accuracy | Test Accuracy |
|-------|-------------------|---------------------|---------------|
| Random Forest | 1.0 | 0.8408 | 0.8324 |
| Logistic Regression | 0.886 | 0.883 | 0.879 |

Sources:
- [pytorch_ipynb/transformer/1_distilbert-as-feature-extractor.ipynb:938-986]()

## 3. Fine-tuning Transformer Models

Fine-tuning adapts the pre-trained transformer model to specific downstream tasks by updating some or all of the model parameters.

### 3.1 Last Layers Fine-tuning

This approach freezes the early layers of the pre-trained model and only fine-tunes the later layers and classification head, which is an efficient way to adapt the model to a new task while minimizing computational resources.

```mermaid
graph TD
    subgraph "DistilBERT Model"
        A["Embedding Layer (Frozen)"] --> B["Transformer Layers 1-5 (Frozen)"]
        B --> C["Last Transformer Layer (Trainable)"]
        C --> D["Pre-classifier (Trainable)"]
        D --> E["Classifier Head (Trainable)"]
    end
    
    F["Input Text"] --> A
    E --> G["Classification Output"]
```

Sources:
- [pytorch-lightning_ipynb/transformer/distilbert-finetune-last-layers.ipynb:15-19]()
- [pytorch-lightning_ipynb/transformer/distilbert-finetune-last-layers.ipynb:878-891]()
- [pytorch-lightning_ipynb/transformer/distilbert-finetune-last-layers.ipynb:886-904]()

### 3.2 Full Model Fine-tuning

This approach fine-tunes all layers of the pre-trained model, which can potentially yield better performance but requires more computational resources.

```mermaid
graph TD
    subgraph "DistilBERT Model"
        A["Embedding Layer (Trainable)"] --> B["Transformer Layers (All Trainable)"]
        B --> C["Pre-classifier (Trainable)"]
        C --> D["Classifier Head (Trainable)"]
    end
    
    E["Input Text"] --> A
    D --> F["Classification Output"]
```

Sources:
- [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii.ipynb:15-17]()
- [pytorch_ipynb/transformer/distilbert-hf-finetuning.ipynb:15-17]()

### 3.3 Implementation with PyTorch Lightning

The repository implements fine-tuning using PyTorch Lightning, which provides a more structured approach to model training, including automatic handling of training loops, device management, and logging.

```python
class DistilBERTClassifier(pl.LightningModule):
    def __init__(self, n_classes, learning_rate=2e-5):
        super().__init__()
        self.n_classes = n_classes
        self.learning_rate = learning_rate
        self.model = AutoModelForSequenceClassification.from_pretrained(
            "distilbert-base-uncased", num_labels=n_classes)
        
    def forward(self, input_ids, attention_mask, labels=None):
        return self.model(
            input_ids=input_ids,
            attention_mask=attention_mask,
            labels=labels
        )
    
    def training_step(self, batch, batch_idx):
        outputs = self(
            input_ids=batch["input_ids"],
            attention_mask=batch["attention_mask"],
            labels=batch["label"]
        )
        self.log("train_loss", outputs.loss)
        return outputs.loss
    
    # Validation, test steps, and optimizer configuration...
```

The PyTorch Lightning implementation includes:

1. **Data Module**: Encapsulating data loading, preparation, and batching
2. **Model Module**: Handling forward pass, loss calculation, and optimization
3. **Trainer**: Simplifying the training loop, validation, and testing

Sources:
- [pytorch-lightning_ipynb/transformer/distilbert-finetune-last-layers.ipynb]()
- [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii.ipynb]()

## 4. Implementation Patterns and Workflows

The transformer models in the repository follow consistent patterns for data preparation, model creation, and training.

### 4.1 Data Preprocessing Workflow

```mermaid
flowchart TD
    A["Load Dataset"] --> B["Tokenize Text"]
    B --> C["Create Dataset Class"]
    C --> D["Create DataLoaders"]
    D --> E["Feed to Model"]
    
    subgraph "Tokenization"
        B1["Split into tokens"] --> B2["Convert to IDs"]
        B2 --> B3["Add special tokens"]
        B3 --> B4["Create attention mask"]
        B4 --> B5["Pad/truncate sequences"]
    end
    
    B --> B1
```

Sources:
- [pytorch_ipynb/transformer/1_distilbert-as-feature-extractor.ipynb:672-691]()
- [pytorch-lightning_ipynb/transformer/distilbert-finetune-last-layers.ipynb:677-699]()

### 4.2 PyTorch vs. PyTorch Lightning Implementation

|                       | PyTorch Implementation | PyTorch Lightning Implementation |
|-----------------------|------------------------|----------------------------------|
| **Training Loop**     | Manual                 | Automatic                        |
| **Device Management** | Manual                 | Automatic                        |
| **Logging**           | Manual                 | Automatic with callbacks         |
| **Code Structure**    | More flexible          | More structured                  |
| **Learning Process**  | Lower abstraction      | Higher abstraction               |

### 4.3 Key Components and Classes

The transformer implementations use the following key components:

1. **Tokenizer**: `AutoTokenizer` from Hugging Face, configured for DistilBERT
2. **Models**:
   - Feature Extraction: `AutoModel` for base model without classification head
   - Fine-tuning: `AutoModelForSequenceClassification` for classification
3. **Dataset Classes**: Custom classes implementing PyTorch's `Dataset` for efficient data loading
4. **Training Utilities**: Either manual training loops or PyTorch Lightning's `Trainer` class

## 5. Applications and Use Cases

### 5.1 Sentiment Analysis

The most common application demonstrated in the repository is sentiment analysis using the IMDB movie reviews dataset:

- 50,000 movie reviews labeled as positive (1) or negative (0)
- Binary classification task
- Both feature extraction and fine-tuning approaches show good performance

### 5.2 Multi-label Classification

The repository also demonstrates multi-label classification with DistilBERT using the toxicity dataset:

- Classifying text into multiple toxicity categories
- Each text can belong to multiple categories
- Fine-tuning approach for multi-label output

Sources:
- [pytorch_ipynb/transformer/distilbert-v0.ipynb:15-20]()

## 6. Summary

The transformer model implementations in this repository provide comprehensive examples of how to:

1. Use pre-trained transformer models (specifically DistilBERT) as feature extractors
2. Fine-tune transformer models for specific tasks
3. Implement transformers in both PyTorch and PyTorch Lightning
4. Apply transformers to text classification tasks

These implementations serve as useful starting points for applying transformer models to other NLP tasks and datasets.

---

# Page: DistilBERT as Feature Extractor

# DistilBERT as Feature Extractor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [pytorch-lightning_ipynb/transformer/distilbert-finetune-last-layers.ipynb](pytorch-lightning_ipynb/transformer/distilbert-finetune-last-layers.ipynb)
- [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii.ipynb](pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii.ipynb)
- [pytorch-lightning_ipynb/transformer/figures/finetuning-i.png](pytorch-lightning_ipynb/transformer/figures/finetuning-i.png)
- [pytorch-lightning_ipynb/transformer/figures/finetuning-ii.png](pytorch-lightning_ipynb/transformer/figures/finetuning-ii.png)
- [pytorch_ipynb/cnn/cnn-embetter-mobilenet.ipynb](pytorch_ipynb/cnn/cnn-embetter-mobilenet.ipynb)
- [pytorch_ipynb/cnn/images/feature-extractor.png](pytorch_ipynb/cnn/images/feature-extractor.png)
- [pytorch_ipynb/transformer/1_distilbert-as-feature-extractor.ipynb](pytorch_ipynb/transformer/1_distilbert-as-feature-extractor.ipynb)
- [pytorch_ipynb/transformer/1_distilbert-as-feature-extractor_without-dcollate.ipynb](pytorch_ipynb/transformer/1_distilbert-as-feature-extractor_without-dcollate.ipynb)
- [pytorch_ipynb/transformer/distilbert-hf-finetuning.ipynb](pytorch_ipynb/transformer/distilbert-hf-finetuning.ipynb)
- [pytorch_ipynb/transformer/distilbert-hf-finetuning_without-dcollate.ipynb](pytorch_ipynb/transformer/distilbert-hf-finetuning_without-dcollate.ipynb)
- [pytorch_ipynb/transformer/distilbert-v0.ipynb](pytorch_ipynb/transformer/distilbert-v0.ipynb)
- [pytorch_ipynb/transformer/figures/feature-extractor.jpeg](pytorch_ipynb/transformer/figures/feature-extractor.jpeg)
- [pytorch_ipynb/transformer/figures/finetuning-ii.png](pytorch_ipynb/transformer/figures/finetuning-ii.png)

</details>



This page explains how to use DistilBERT as a feature extractor for natural language processing (NLP) tasks. While other pages cover fine-tuning approaches, here we focus on using a pre-trained DistilBERT model to extract features (embeddings) that can be used as input to traditional machine learning algorithms. For information about fine-tuning DistilBERT, see [DistilBERT Fine-tuning](#4.2).

## Overview

Feature extraction with transformer models allows you to leverage their powerful text understanding capabilities without needing to fine-tune the entire model. In this approach, we use DistilBERT to convert text inputs into fixed-length numerical vectors (embeddings), which are then used as features for training traditional machine learning models like logistic regression or random forest classifiers.

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        A["Text Input"] --> B["Tokenization"]
    end
    
    subgraph "DistilBERT Model"
        B --> C["Forward Pass Through\nFrozen DistilBERT"]
        C --> D["Extract CLS Token\nEmbeddings"]
    end
    
    subgraph "Traditional ML Space"
        D --> E["Train ML Models\n(sklearn)"]
        E --> F["Predictions"]
    end
    
    style A fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
```

The key advantage of this approach is efficiency - you don't need to train the complex transformer model and can use simpler, more interpretable models that leverage DistilBERT's understanding of language.

Sources: [pytorch_ipynb/transformer/1_distilbert-as-feature-extractor.ipynb:15-18]()

## How Feature Extraction Works

With transformer models like DistilBERT, feature extraction typically works by:

1. Processing the input text through the pre-trained model
2. Extracting the hidden state representation (often the CLS token)
3. Using this representation as input features for downstream models

```mermaid
flowchart TD
    A["Input Text"] --> B["DistilBertTokenizer"]
    B -- "input_ids,\nattention_mask" --> C["DistilBertModel"]
    C --> D["last_hidden_state"]
    D --> E["Extract CLS Token\n(first token)"]
    E --> F["Feature Vector\n(768 dimensions)"]
    F --> G["Traditional ML\nClassifier"]
    
    style A fill:#f5f5f5,stroke:#333
    style G fill:#f5f5f5,stroke:#333
```

The CLS (classification) token is a special token added to the beginning of each input sequence by the tokenizer. After processing through the model, the representation of this token serves as a summary of the entire text sequence.

Sources: [pytorch_ipynb/transformer/1_distilbert-as-feature-extractor.ipynb:757-761](), [pytorch_ipynb/transformer/1_distilbert-as-feature-extractor.ipynb:839-841]()

## Implementation Walkthrough

Let's examine the implementation of using DistilBERT as a feature extractor for sentiment analysis on the IMDB movie review dataset.

### 1. Dataset Preparation

The implementation works with the IMDB movie review dataset, which consists of 50,000 movie reviews labeled as positive (1) or negative (0).

```mermaid
flowchart LR
    A["IMDB Dataset"] --> B["Data Preparation"]
    B --> C["Split into Train/Val/Test"]
    C --> D["Create CSV Files"]
    D --> E["Load with HuggingFace\ndatasets Library"]
    
    style A fill:#f5f5f5,stroke:#333
    style E fill:#f5f5f5,stroke:#333
```

Sources: [pytorch_ipynb/transformer/1_distilbert-as-feature-extractor.ipynb:92-162](), [pytorch_ipynb/transformer/1_distilbert-as-feature-extractor.ipynb:435-454]()

### 2. Tokenization and Numericalization

Before feeding text to the DistilBERT model, it needs to be tokenized and converted to numerical input:

```python
tokenizer = AutoTokenizer.from_pretrained("distilbert-base-uncased")
def tokenize_text(batch):
    return tokenizer(batch["text"], truncation=True, padding=True)
imdb_tokenized = imdb_dataset.map(tokenize_text, batched=True, batch_size=None)
```

This converts text into inputs containing `input_ids` and `attention_mask` tensors that DistilBERT can process.

Sources: [pytorch_ipynb/transformer/1_distilbert-as-feature-extractor.ipynb:672-741]()

### 3. Loading Pre-trained DistilBERT

The implementation loads a pre-trained DistilBERT model as a feature extractor:

```python
from transformers import AutoModel
model = AutoModel.from_pretrained("distilbert-base-uncased")
model.to(device)
```

Note how we use `AutoModel` rather than `AutoModelForSequenceClassification`. This is because we're only interested in the base model's outputs (hidden states), not the classification head.

Sources: [pytorch_ipynb/transformer/1_distilbert-as-feature-extractor.ipynb:777-781]()

### 4. Feature Extraction Process

The core feature extraction process involves:

```mermaid
flowchart TB
    A["get_output_embeddings(batch)"] --> B["Move Tensors to Device"]
    B --> C["Forward Pass through Model"]
    C --> D["Extract last_hidden_state[:, 0]\n(CLS Token)"]
    D --> E["Return as NumPy Array"]
    
    style A fill:#f5f5f5,stroke:#333
    style E fill:#f5f5f5,stroke:#333
```

The key function for feature extraction:

```python
def get_output_embeddings(batch):
    inputs = {key:tensor.to(device) for key,tensor in batch.items() if key != "label"}
    with torch.inference_mode():
        output = model(**inputs).last_hidden_state[:, 0]
    return {"features": output.cpu().numpy()}
```

This extracts the hidden representation of the CLS token (the first token, indexed as 0) from the model's last hidden state.

Sources: [pytorch_ipynb/transformer/1_distilbert-as-feature-extractor.ipynb:839-841](), [pytorch_ipynb/transformer/1_distilbert-as-feature-extractor.ipynb:848-855]()

### 5. Using Features with Traditional ML Models

Once features are extracted, they can be used with traditional ML models:

```python
X_train = np.array(imdb_features["train"]["features"])
y_train = np.array(imdb_features["train"]["label"])

# Random Forest
rf = RandomForestClassifier()
rf.fit(X_train, y_train)

# Logistic Regression
lr = LogisticRegression(max_iter=1000)
lr.fit(X_train, y_train)
```

The extracted features are 768-dimensional vectors (DistilBERT's hidden size) that contain semantic information about the input text.

Sources: [pytorch_ipynb/transformer/1_distilbert-as-feature-extractor.ipynb:917-986]()

## Complete Implementation Flow

Here's a diagram showing the complete implementation flow:

```mermaid
flowchart TD
    subgraph "Data Preparation"
        A["IMDB Dataset"] --> B["Train/Val/Test Split"]
    end
    
    subgraph "Tokenization"
        B --> C["AutoTokenizer.from_pretrained()"]
        C --> D["tokenize_text() function"]
        D --> E["imdb_tokenized dataset"]
    end
    
    subgraph "Model Loading"
        E --> F["AutoModel.from_pretrained()"]
    end
    
    subgraph "Feature Extraction"
        F --> G["get_output_embeddings()"]
        G --> H["last_hidden_state[:, 0]"]
        H --> I["NumPy Arrays\n(X_train, X_val, X_test)"]
    end
    
    subgraph "Traditional ML"
        I --> J["Train RandomForestClassifier"]
        I --> K["Train LogisticRegression"]
        J --> L["Model Evaluation"]
        K --> L
    end
    
    style A fill:#f5f5f5,stroke:#333
    style L fill:#f5f5f5,stroke:#333
```

Sources: [pytorch_ipynb/transformer/1_distilbert-as-feature-extractor.ipynb]()

## Performance Results

The implementation shows that using DistilBERT as a feature extractor yields strong performance on the IMDB sentiment analysis task:

| Model | Training Accuracy | Validation Accuracy | Test Accuracy |
|-------|-------------------|---------------------|---------------|
| Random Forest | 100.0% | 84.08% | 83.24% |
| Logistic Regression | 88.65% | 88.30% | 87.94% |

These results demonstrate that:
1. Logistic regression performs better than random forest for this task
2. The feature extraction approach achieves strong performance without fine-tuning the entire model
3. Random forest shows signs of overfitting (perfect training accuracy but lower validation/test accuracy)

Sources: [pytorch_ipynb/transformer/1_distilbert-as-feature-extractor.ipynb:937-986]()

## When to Use Feature Extraction vs. Fine-tuning

Feature extraction with DistilBERT is most appropriate when:

1. You have limited computational resources
2. You want to experiment quickly with different ML algorithms
3. You need interpretable models (e.g., logistic regression)
4. Your downstream task is similar to what DistilBERT was pre-trained on

Fine-tuning (covered in [DistilBERT Fine-tuning](#4.2)) may be better when:
1. You have sufficient computational resources
2. You need to squeeze out maximum performance
3. Your task requires learning task-specific language nuances
4. You have enough labeled data for your specific task

## Implementation Considerations

When implementing DistilBERT as a feature extractor, keep these points in mind:

1. **Model Selection**: The base model (`distilbert-base-uncased`) is used rather than task-specific variants
2. **CLS Token Extraction**: The first token (CLS) representation is used as a summary of the entire text
3. **No Gradient Computation**: The model is used in inference mode with `torch.inference_mode()` since we don't need gradients
4. **Batch Processing**: The implementation processes data in batches for efficiency
5. **Device Management**: Tensors are explicitly moved to the appropriate device (CPU/GPU) for processing

Sources: [pytorch_ipynb/transformer/1_distilbert-as-feature-extractor.ipynb:777-781](), [pytorch_ipynb/transformer/1_distilbert-as-feature-extractor.ipynb:848-855]()

## Extending to Other Tasks

This feature extraction approach can be extended to other NLP tasks beyond sentiment analysis. The key steps remain the same:

1. Prepare your labeled text dataset
2. Tokenize the text using DistilBERT's tokenizer
3. Extract CLS token embeddings using a pre-trained DistilBERT model
4. Train traditional ML models on these embeddings for your specific task

Potential tasks include text classification, spam detection, topic categorization, and more.

---

# Page: DistilBERT Fine-tuning

# DistilBERT Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [pytorch-lightning_ipynb/transformer/distilbert-finetune-last-layers.ipynb](pytorch-lightning_ipynb/transformer/distilbert-finetune-last-layers.ipynb)
- [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii-amp/distilbert-finetuning-ii-2.ipynb](pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii-amp/distilbert-finetuning-ii-2.ipynb)
- [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii-amp/distilbert-finetuning-ii-amp16.ipynb](pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii-amp/distilbert-finetuning-ii-amp16.ipynb)
- [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii-amp/distilbert-finetuning-ii-ampb16.ipynb](pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii-amp/distilbert-finetuning-ii-ampb16.ipynb)
- [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii-amp/figures/finetuning-ii.png](pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii-amp/figures/finetuning-ii.png)
- [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii.ipynb](pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii.ipynb)
- [pytorch-lightning_ipynb/transformer/figures/finetuning-i.png](pytorch-lightning_ipynb/transformer/figures/finetuning-i.png)
- [pytorch-lightning_ipynb/transformer/figures/finetuning-ii.png](pytorch-lightning_ipynb/transformer/figures/finetuning-ii.png)
- [pytorch_ipynb/transformer/1_distilbert-as-feature-extractor.ipynb](pytorch_ipynb/transformer/1_distilbert-as-feature-extractor.ipynb)
- [pytorch_ipynb/transformer/distilbert-hf-finetuning.ipynb](pytorch_ipynb/transformer/distilbert-hf-finetuning.ipynb)
- [pytorch_ipynb/transformer/distilbert-v0.ipynb](pytorch_ipynb/transformer/distilbert-v0.ipynb)
- [pytorch_ipynb/transformer/figures/feature-extractor.jpeg](pytorch_ipynb/transformer/figures/feature-extractor.jpeg)
- [pytorch_ipynb/transformer/figures/finetuning-ii.png](pytorch_ipynb/transformer/figures/finetuning-ii.png)

</details>



This document describes approaches for fine-tuning DistilBERT models for specific downstream tasks. While [DistilBERT as Feature Extractor](#4.1) covers using pre-trained models to extract features for traditional ML classifiers, this page focuses on adapting the pre-trained DistilBERT model itself through fine-tuning techniques.

## Introduction to Fine-tuning

Fine-tuning adapts a pre-trained model to a specific task by continuing training on a task-specific dataset with a task-specific output layer. For DistilBERT, this typically involves adding a classification head on top of the pre-trained transformer model and training the entire model or parts of it on labeled data.

### Fine-tuning vs. Feature Extraction

```mermaid
flowchart LR
    subgraph "Feature Extraction"
        P1["Pre-trained DistilBERT"] --> |"Extract CLS token\nembeddings"| F["Fixed Features"]
        F --> C1["Traditional ML\nClassifier"]
    end
    
    subgraph "Fine-tuning"
        P2["Pre-trained DistilBERT"] --> |"Update weights"| A["Adapted DistilBERT"]
        A --> C2["Task-specific\nClassifier Head"]
    end
    
    style P1 stroke-width:2px
    style P2 stroke-width:2px
```

**Key differences between approaches:**

| Approach | Model Weights | Computation | Performance | Use Case |
|----------|---------------|-------------|-------------|----------|
| Feature Extraction | Fixed | Lower (once features are extracted) | Good for simple tasks | Limited data, similar domain to pre-training |
| Fine-tuning | Updated | Higher (requires full model training) | Better for complex tasks | Sufficient task-specific data, domain shift |

Sources: [pytorch_ipynb/transformer/1_distilbert-as-feature-extractor.ipynb](), [pytorch-lightning_ipynb/transformer/distilbert-finetune-last-layers.ipynb]()

## Fine-tuning Approaches

The repository implements three main approaches to fine-tuning DistilBERT:

```mermaid
flowchart TD
    A["Pre-trained DistilBERT"] --> B["Full Model Fine-tuning"]
    A --> C["Last Layers Fine-tuning"]
    A --> D["Hugging Face API Fine-tuning"]
    
    B --> E["Update all parameters"]
    C --> F["Freeze base layers\nUpdate only output layers"]
    D --> G["Use Hugging Face Trainer API"]
```

Sources: [pytorch-lightning_ipynb/transformer/distilbert-finetune-last-layers.ipynb](), [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii.ipynb](), [pytorch_ipynb/transformer/distilbert-hf-finetuning.ipynb]()

### Model Architecture for Fine-tuning

```mermaid
flowchart TD
    subgraph "DistilBertForSequenceClassification"
        subgraph "DistilBert Model"
            A["Embeddings Layer"] --> B["Transformer Layer 0"]
            B --> C["Transformer Layer 1"]
            C --> D["Transformer Layer 2"]
            D --> E["Transformer Layer 3"]
            E --> F["Transformer Layer 4"]
            F --> G["Transformer Layer 5"]
        end
        
        G --> H["pre_classifier\n(Linear 768x768)"]
        H --> I["classifier\n(Linear 768x2)"]
    end
    
    subgraph "Last Layers Approach"
        J["Freeze parameters"] --> A & B & C & D & E & F
        K["Update parameters"] --> G & H & I
    end
    
    subgraph "Full Fine-tuning Approach"
        L["Update all parameters"] --> A & B & C & D & E & F & G & H & I
    end
```

Sources: [pytorch-lightning_ipynb/transformer/distilbert-finetune-last-layers.ipynb:882-941]()

## Implementation with PyTorch Lightning

### Data Preparation

The implementation uses the IMDB movie review dataset for sentiment analysis (binary classification):

1. Load dataset (from Hugging Face `datasets` or local CSV files)
2. Tokenize text using DistilBERT tokenizer
3. Create PyTorch Dataset and DataLoader objects

```mermaid
flowchart LR
    A["IMDB Dataset"] --> B["Text Tokenization"]
    B --> C["PyTorch Dataset"]
    C --> D["DataLoader"]
    D --> E["Training Loop"]
```

Sources: [pytorch-lightning_ipynb/transformer/distilbert-finetune-last-layers.ipynb:90-836]()

### Model Configuration for Last-Layer Fine-tuning

For selectively fine-tuning just the last layers:

```mermaid
flowchart TD
    A["Load Pre-trained Model"] --> B["Freeze All Parameters"]
    B --> C["Unfreeze Last Layer(s)"]
    C --> D["Set Up Lightning Module"]
    D --> E["Training"]
```

The core code for freezing layers:

```python
# 1. Load model
model = AutoModelForSequenceClassification.from_pretrained(
    "distilbert-base-uncased", num_labels=2)

# 2. Freeze all layers
for param in model.parameters():
    param.requires_grad = False

# 3. Unfreeze last layer(s)
for param in model.pre_classifier.parameters():
    param.requires_grad = True
for param in model.classifier.parameters():
    param.requires_grad = True
```

Sources: [pytorch-lightning_ipynb/transformer/distilbert-finetune-last-layers.ipynb:878-904]()

### PyTorch Lightning Module

The Lightning module implementation encapsulates the training, validation, and testing loops:

```mermaid
flowchart TD
    subgraph "DistilBERTModule"
        A["__init__"] --> |"Initialize model"| B["training_step"]
        A --> C["validation_step"]
        A --> D["test_step"]
        A --> E["configure_optimizers"]
        B --> |"Loss & metrics"| F["Log & Monitor"]
        C --> F
        D --> F
    end
```

Sources: [pytorch-lightning_ipynb/transformer/distilbert-finetune-last-layers.ipynb:1057-1111](), [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii.ipynb:1058-1112]()

### Training Process

```mermaid
flowchart LR
    A["DataModule"] --> B["PyTorch Lightning Trainer"]
    C["DistilBERT Module"] --> B
    B --> D["Callbacks\n(Early Stopping, Checkpointing)"]
    B --> E["GPU Acceleration"]
    B --> F["Training Loop"]
    F --> G["Evaluation"]
```

Sources: [pytorch-lightning_ipynb/transformer/distilbert-finetune-last-layers.ipynb:1113-1160](), [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii.ipynb:1114-1161]()

## Performance Optimization Techniques

### Automatic Mixed Precision (AMP)

Automatic Mixed Precision training is implemented to improve training efficiency by using a mix of float16 and float32 precision:

```mermaid
flowchart LR
    A["DistilBERT Model"] --> B["Lightning Trainer"]
    B --> C["precision='16-mixed'"]
    C --> D["Faster Training"]
    C --> E["Lower Memory Usage"]
    C --> F["Similar Accuracy"]
```

Sources: [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii-amp/distilbert-finetuning-ii-amp16.ipynb](), [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii-amp/distilbert-finetuning-ii-2.ipynb]()

### Batch Size Considerations

The implementation explores different batch sizes for optimal training:

| Batch Size | Memory Usage | Training Speed | Gradient Stability |
|------------|--------------|----------------|-------------------|
| 8 | Lower | Slower | Less stable |
| 12 | Medium | Medium | Medium |
| 16 | Higher | Faster | More stable |

Larger batch sizes with mixed precision can significantly improve training efficiency.

Sources: [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii-amp/distilbert-finetuning-ii-ampb16.ipynb]()

## Hugging Face Integration

For simpler use cases, the repository also demonstrates fine-tuning using Hugging Face's higher-level APIs:

```mermaid
flowchart TD
    A["Load Dataset"] --> B["Tokenize with AutoTokenizer"]
    B --> C["Load Pre-trained Model"]
    C --> D["Define TrainingArguments"]
    D --> E["Use Hugging Face Trainer"]
    E --> F["Save Fine-tuned Model"]
```

This approach requires less boilerplate code but offers less flexibility compared to the PyTorch Lightning implementation.

Sources: [pytorch_ipynb/transformer/distilbert-hf-finetuning.ipynb]()

## Comparing Fine-tuning Approaches

| Approach | Pros | Cons | Performance | Implementation Complexity |
|----------|------|------|-------------|---------------------------|
| Full Model Fine-tuning | Best performance, Complete adaptation | High computational requirements, Possible catastrophic forgetting | Excellent | Medium |
| Last Layer Fine-tuning | Much faster training, Preserves pre-trained knowledge | Potentially lower performance on domain shifts | Good | Low |
| Hugging Face API | Simplest implementation, Well-tested | Less control over training process | Good | Very Low |
| With AMP | Faster training, Less memory | Potential numerical instability | Similar | Medium |

Sources: [pytorch-lightning_ipynb/transformer/distilbert-finetune-last-layers.ipynb](), [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii.ipynb](), [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii-amp/distilbert-finetuning-ii-amp16.ipynb](), [pytorch_ipynb/transformer/distilbert-hf-finetuning.ipynb]()

## Summary

This page documented various approaches for fine-tuning DistilBERT models. These techniques allow efficient adaptation of pre-trained language models to specific downstream tasks while balancing performance and computational requirements. The implementations demonstrate best practices using both PyTorch Lightning and Hugging Face's transformers library.

---

# Page: Advanced Transformer Techniques

# Advanced Transformer Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii-amp/distilbert-finetuning-ii-2.ipynb](pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii-amp/distilbert-finetuning-ii-2.ipynb)
- [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii-amp/distilbert-finetuning-ii-amp16.ipynb](pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii-amp/distilbert-finetuning-ii-amp16.ipynb)
- [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii-amp/distilbert-finetuning-ii-ampb16.ipynb](pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii-amp/distilbert-finetuning-ii-ampb16.ipynb)
- [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii-amp/figures/finetuning-ii.png](pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii-amp/figures/finetuning-ii.png)

</details>



This document covers advanced optimization techniques for training and fine-tuning transformer models, with a primary focus on Automatic Mixed Precision (AMP) training with PyTorch Lightning. For basic transformer concepts and standard fine-tuning approaches, see [DistilBERT Fine-tuning](#4.2).

## 1. Mixed Precision Training

Mixed precision training is a technique that uses lower-precision formats (like 16-bit floating point) during parts of the training process while maintaining model accuracy comparable to full 32-bit precision training. This optimization significantly reduces memory usage and accelerates training on modern GPUs with tensor cores.

### 1.1 Types of Mixed Precision

```mermaid
flowchart LR
    A["Full Precision (FP32)"] --> B["Mixed Precision"]
    B --> C["FP16 (IEEE Half)"]
    B --> D["BF16 (Brain Float)"]
    
    C --> E["Better memory efficiency<br>More speed up<br>Risk of underflow"]
    D --> F["Better numerical stability<br>Same exponent range as FP32<br>Less precision in mantissa"]
```

**Sources:** [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii-amp/distilbert-finetuning-ii-amp16.ipynb:1023-1035](), [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii-amp/distilbert-finetuning-ii-ampb16.ipynb:1023-1035]()

The two common formats used in mixed precision training are:

1. **FP16 (IEEE 16-bit floating point)**
   - Uses 1 sign bit, 5 exponent bits, 10 mantissa bits
   - Provides significant memory savings and computational speedups
   - More susceptible to numerical underflow/overflow issues

2. **BF16 (Brain Float 16-bit)**
   - Uses 1 sign bit, 8 exponent bits, 7 mantissa bits
   - Maintains the same dynamic range as FP32
   - Better numerical stability than FP16
   - Particularly effective for training large transformer models

### 1.2 Benefits of Mixed Precision Training

| Benefit | Description |
|---------|-------------|
| Reduced memory usage | 16-bit formats use half the memory of 32-bit formats |
| Faster computation | Modern GPUs with tensor cores achieve higher throughput with 16-bit operations |
| Faster data transfers | Less data needs to be moved between GPU and memory |
| Enables larger models/batches | Can fit larger models or bigger batch sizes with the same memory budget |

**Sources:** [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii-amp/distilbert-finetuning-ii-amp16.ipynb](), [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii-amp/distilbert-finetuning-ii-ampb16.ipynb]()

## 2. Implementing Mixed Precision with PyTorch Lightning

PyTorch Lightning simplifies the implementation of mixed precision training through its `Trainer` class. This allows you to enable mixed precision with a single parameter.

```mermaid
flowchart TD
    A["DistilBERT Model"] --> B["LightningModule Wrapper"]
    B --> C["Lightning Trainer"]
    
    C --> D["precision=16 (FP16)"]
    C --> E["precision='bf16' (BFloat16)"]
    C --> F["precision=32 (FP32)"]
    
    D --> G["Automatic Mixed Precision (amp)"]
    E --> G
    
    G --> H["Master weights in FP32"]
    G --> I["Forward/backward in lower precision"]
    G --> J["Loss scaling to prevent underflow"]
```

**Diagram: Mixed Precision Training Flow with PyTorch Lightning**

**Sources:** [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii-amp/distilbert-finetuning-ii-amp16.ipynb:1023-1035](), [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii-amp/distilbert-finetuning-ii-ampb16.ipynb:1023-1035]()

### 2.1 Code Implementation

To enable mixed precision training in PyTorch Lightning, a single parameter is added to the `Trainer` initialization:

For FP16:
```python
trainer = L.Trainer(
    max_epochs=3,
    precision=16,  # Enable FP16 mixed precision
    accelerator="gpu",
    devices=[0]
)
```

For BFloat16:
```python
trainer = L.Trainer(
    max_epochs=3,
    precision="bf16",  # Enable BFloat16 mixed precision
    accelerator="gpu",
    devices=[1]
)
```

The model definition doesn't need to change when using mixed precision. PyTorch Lightning handles all the complexity behind the scenes.

**Sources:** [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii-amp/distilbert-finetuning-ii-amp16.ipynb:1026-1035](), [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii-amp/distilbert-finetuning-ii-ampb16.ipynb:1026-1035]()

### 2.2 LightningModule for DistilBERT

The `LightningModule` wraps the Hugging Face DistilBERT model, providing the training, validation, and testing logic regardless of the precision used:

```mermaid
classDiagram
    class LightningModel {
        +model: DistilBertForSequenceClassification
        +learning_rate: float
        +val_acc: MulticlassAccuracy
        +test_acc: MulticlassAccuracy
        +forward(input_ids, attention_mask, labels)
        +training_step(batch, batch_idx)
        +validation_step(batch, batch_idx)
        +test_step(batch, batch_idx)
        +configure_optimizers()
    }
    
    LightningModel --|> LightningModule
    LightningModel o-- DistilBertForSequenceClassification
```

**Diagram: LightningModule Structure for DistilBERT Fine-tuning**

**Sources:** [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii-amp/distilbert-finetuning-ii-2.ipynb:844-893](), [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii-amp/distilbert-finetuning-ii-ampb16.ipynb:844-893](), [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii-amp/distilbert-finetuning-ii-amp16.ipynb:844-893]()

## 3. Performance Comparison

The implementation in this repository includes a comparison between different precision modes. Training the same DistilBERT model on the IMDB sentiment classification dataset with different precision settings yields significant differences in training time.

| Precision | Training Time | Test Accuracy | Memory Usage |
|-----------|---------------|---------------|--------------|
| FP32 (standard) | 19.71 min | 93.28% | 1x (baseline) |
| BF16 | 6.12 min | 92.78% | ~0.5x |
| FP16 | 5.53 min | 92.83% | ~0.5x |

**Sources:** [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii-amp/distilbert-finetuning-ii-2.ipynb:1057-1059](), [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii-amp/distilbert-finetuning-ii-ampb16.ipynb:1057-1059](), [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii-amp/distilbert-finetuning-ii-amp16.ipynb:1057-1059]()

Key observations:
- Mixed precision training (both FP16 and BF16) is approximately 3-3.5x faster than full precision
- Test accuracy remains comparable across all precision modes (within 0.5%)
- Memory usage is roughly halved with mixed precision, allowing for larger batch sizes or models

## 4. Implementation Architecture

The implementation follows a structured approach to fine-tune DistilBERT with mixed precision:

```mermaid
flowchart TD
    subgraph "Data Processing"
        A["Load IMDB Dataset"] --> B["Tokenize with DistilBERT Tokenizer"]
        B --> C["Create DataLoaders"]
    end
    
    subgraph "Model Setup"
        D["Initialize DistilBERT Model"] --> E["Wrap in LightningModule"]
        E --> F["Define Optimizer and Metrics"]
    end
    
    subgraph "Training Configuration"
        G["Set Up Callbacks"] --> H["Configure Lightning Trainer"]
        H --> I["Set Precision (16, bf16, or 32)"]
    end
    
    C --> J["Training Process"]
    F --> J
    I --> J
    
    J --> K["Model Evaluation"]
```

**Diagram: DistilBERT Fine-tuning Pipeline with Mixed Precision**

**Sources:** [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii-amp/distilbert-finetuning-ii-amp16.ipynb](), [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii-amp/distilbert-finetuning-ii-ampb16.ipynb](), [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii-amp/distilbert-finetuning-ii-2.ipynb]()

## 5. Additional Advanced Techniques

Beyond mixed precision training, several other advanced techniques can be employed when working with transformer models:

### 5.1 Layer Freezing

Freezing certain layers of the transformer during fine-tuning can reduce memory requirements and training time, particularly useful for very large models:

```python
# Example: Freeze embeddings and first N transformer layers
for param in model.distilbert.embeddings.parameters():
    param.requires_grad = False
    
for i in range(4):  # Freeze first 4 layers
    for param in model.distilbert.transformer.layer[i].parameters():
        param.requires_grad = False
```

### 5.2 Gradient Accumulation

Gradient accumulation allows for effective training with larger batch sizes by accumulating gradients across multiple forward/backward passes before updating weights:

```python
trainer = L.Trainer(
    accumulate_grad_batches=4,  # Accumulate gradients over 4 batches
    max_epochs=3,
    precision=16
)
```

### 5.3 Efficient Parameter-Saving Methods

Several methods exist to fine-tune transformers while updating only a small subset of parameters:

| Method | Description | Memory Savings |
|--------|-------------|----------------|
| Adapter Layers | Insert small trainable layers between transformer blocks | Very high |
| LoRA (Low-Rank Adaptation) | Add low-rank decomposition matrices to key transformer weights | Very high |
| Prefix Tuning | Add trainable prefix vectors to keys and values in attention | High |
| Prompt Tuning | Optimize continuous prompt vectors while freezing the model | High |

These techniques, combined with mixed precision training, represent the cutting edge of efficient transformer fine-tuning, allowing for adaptation of larger models with limited computational resources.

## Conclusion

Mixed precision training offers a powerful optimization for transformer models, significantly reducing training time and memory usage while maintaining comparable accuracy. The PyTorch Lightning implementation demonstrated in this repository makes it straightforward to apply these techniques to DistilBERT and other transformer models. By combining mixed precision with other advanced techniques like gradient accumulation and efficient parameter-saving methods, even larger transformer models can be effectively fine-tuned on limited hardware.

**Sources:** [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii-amp/distilbert-finetuning-ii-amp16.ipynb](), [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii-amp/distilbert-finetuning-ii-ampb16.ipynb](), [pytorch-lightning_ipynb/transformer/distilbert-finetuning-ii-amp/distilbert-finetuning-ii-2.ipynb]()

---

# Page: Training and Evaluation

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch-lightning_ipynb/kfold/baseline-light-cnn-mnist.ipynb](pytorch-lightning_ipynb/kfold/baseline-light-cnn-mnist.ipynb)
- [pytorch-lightning_ipynb/kfold/kfold-light-cnn-mnist.ipynb](pytorch-lightning_ipynb/kfold/kfold-light-cnn-mnist.ipynb)
- [pytorch_ipynb/helper_data.py](pytorch_ipynb/helper_data.py)
- [pytorch_ipynb/helper_evaluate.py](pytorch_ipynb/helper_evaluate.py)
- [pytorch_ipynb/helper_train.py](pytorch_ipynb/helper_train.py)
- [pytorch_ipynb/helper_utils.py](pytorch_ipynb/helper_utils.py)
- [pytorch_ipynb/kfold/baseline-cnn-mnist.ipynb](pytorch_ipynb/kfold/baseline-cnn-mnist.ipynb)
- [pytorch_ipynb/mechanics/model-pipeline-vgg16.ipynb](pytorch_ipynb/mechanics/model-pipeline-vgg16.ipynb)
- [pytorch_ipynb/ordinal/polat2022_cement.ipynb](pytorch_ipynb/ordinal/polat2022_cement.ipynb)

</details>



This page provides an overview of the training methodologies, evaluation metrics, and validation techniques implemented in the deeplearning-models repository. It covers the core components used for model training, performance assessment, and techniques like K-fold cross-validation that help ensure robust model development. For information about specific model architectures, see [PyTorch Models](#2) and [PyTorch Lightning Models](#3).

## Core Training Approaches

The repository implements two primary approaches to model training: standard PyTorch implementations and PyTorch Lightning implementations. Both follow similar principles but differ in their structure and level of abstraction.

### Standard PyTorch Training

The standard PyTorch training approach involves manually implementing training loops, handling device management, and tracking metrics. The repository provides helper functions that standardize this process.

```mermaid
flowchart TD
    A["Training Process in PyTorch"] --> B["Model Definition"]
    B --> C["Data Preparation"]
    C --> D["Training Loop"]
    D --> E["Batch Processing"]
    E --> F["Forward Pass"]
    F --> G["Loss Computation"]
    G --> H["Backward Pass"]
    H --> I["Optimizer Step"]
    I --> J["Metric Tracking"]
    J --> K["Model Evaluation"]
    
    E -.-> E
```

The primary training function for standard PyTorch models is `train_classifier_simple_v1` in the helper_train.py file:

Sources: [pytorch_ipynb/helper_train.py:15-82]()

This function:
- Takes a model, optimizer, data loaders, and training parameters
- Executes the training loop for the specified number of epochs
- Computes and logs training and validation accuracy after each epoch
- Returns a dictionary of training and validation metrics

A more advanced version, `train_classifier_simple_v2`, adds support for model checkpointing and learning rate scheduling:

Sources: [pytorch_ipynb/helper_train.py:85-162]()

### PyTorch Lightning Training

PyTorch Lightning provides a more structured approach to training, with built-in support for distributed training, device management, and other features. The repository demonstrates this in notebooks like `baseline-light-cnn-mnist.ipynb`.

```mermaid
flowchart TD
    A["Training in PyTorch Lightning"] --> B["LightningModule Definition"]
    B --> C["Define training_step()"]
    B --> D["Define validation_step()"]
    B --> E["Define configure_optimizers()"]
    F["Data Preparation"] --> G["Lightning Trainer Setup"]
    C --> G
    D --> G
    E --> G
    G --> H["trainer.fit()"]
    H --> I["Automatic Device Management"]
    H --> J["Automatic Logging"]
    H --> K["Built-in Callbacks"]
```

The key difference is that PyTorch Lightning abstracts away many of the boilerplate code elements required in standard PyTorch training, allowing for cleaner implementation and easier experimentation.

Sources: [pytorch-lightning_ipynb/kfold/baseline-light-cnn-mnist.ipynb]()

## Evaluation Metrics and Techniques

The repository provides standardized functions for model evaluation, primarily located in `helper_evaluate.py`.

### Key Evaluation Functions

```mermaid
flowchart LR
    A["Evaluation Functions"] --> B["compute_accuracy()"]
    A --> C["compute_epoch_loss()"]
    A --> D["compute_confusion_matrix()"]
    
    B --> E["Percentage Accuracy"]
    C --> F["Cross-Entropy Loss"]
    D --> G["Classification Metrics\n(Precision, Recall, F1)"]
```

The core evaluation functions include:

1. **compute_accuracy**: Calculates classification accuracy as a percentage
   
   Sources: [pytorch_ipynb/helper_evaluate.py:7-22]()

2. **compute_epoch_loss**: Computes the average loss across an entire dataset
   
   Sources: [pytorch_ipynb/helper_evaluate.py:25-40]()

3. **compute_confusion_matrix**: Generates a confusion matrix for detailed classification analysis
   
   Sources: [pytorch_ipynb/helper_evaluate.py:43-73]()

These functions are used throughout the training process to track model performance and are typically called after each epoch to monitor progress.

## K-Fold Cross-Validation

K-fold cross-validation is a technique to assess model performance more robustly by training and evaluating on different data splits. The repository implements this using PyTorch Lightning.

```mermaid
flowchart TD
    A["K-Fold Cross-Validation Process"] --> B["Split Dataset into K Folds"]
    B --> C["For Each Fold"]
    C --> D["Use Current Fold as Validation Set"]
    D --> E["Use Remaining K-1 Folds as Training Set"]
    E --> F["Train Model"]
    F --> G["Evaluate on Validation Fold"]
    G --> H["Store Performance Metrics"]
    C -.-> C
    H --> I["Average Results Across All Folds"]
```

The implementation relies on the `pl_cross` library, which provides specialized functionality for K-fold cross-validation with PyTorch Lightning:

Sources: [pytorch-lightning_ipynb/kfold/kfold-light-cnn-mnist.ipynb:49-59]()

Key aspects of the K-fold implementation:
- The dataset is split into K equal-sized folds
- The model is trained K times, each time using a different fold as the validation set
- Results are aggregated to provide a more robust estimate of model performance

This approach helps reduce variance in performance estimation and provides a better understanding of how well the model generalizes to unseen data.

Sources: [pytorch-lightning_ipynb/kfold/kfold-light-cnn-mnist.ipynb]()

## Special Training Techniques

The repository also includes implementations of specialized training techniques such as ordinal regression, which is particularly useful for problems with ordered categorical labels.

### Ordinal Regression

Ordinal regression handles classification problems where classes have a meaningful order. The repository implements several approaches, including:

- Class distance weighted cross-entropy loss
- Continuous ordinal regression network (CORN)
- Beckham approach

```mermaid
flowchart TD
    A["Ordinal Regression Approaches"] --> B["Class Distance Weighted\nCross-Entropy"]
    A --> C["CORN (Continuous Ordinal\nRegression Network)"]
    A --> D["Beckham Approach"]
    
    B --> E["Penalizes Based on\nDistance Between Classes"]
    C --> F["Multiple Binary Classifiers\nfor Thresholds"]
    D --> G["Regression with Binning"]
```

One example implementation is in the `polat2022_cement.ipynb` notebook, which demonstrates the class distance weighted cross-entropy loss approach for ordinal regression:

Sources: [pytorch_ipynb/ordinal/polat2022_cement.ipynb:3-69]()

This approach applies different weights to misclassifications based on how far they are from the true class, acknowledging that in ordinal problems, some errors are more severe than others.

## Deterministic Training

To ensure reproducibility, the repository provides utility functions for setting random seeds and enforcing deterministic behavior:

```mermaid
flowchart LR
    A["Reproducibility Utilities"] --> B["set_all_seeds()"]
    A --> C["set_deterministic()"]
    
    B --> D["Sets Python, NumPy,\nand PyTorch Seeds"]
    C --> E["Disables Non-Deterministic\nCUDNN Operations"]
```

The `set_all_seeds` function ensures that random operations produce the same results across runs, while `set_deterministic` configures PyTorch to use only deterministic algorithms:

Sources: [pytorch_ipynb/helper_utils.py:7-19]()

## Data Handling for Training

The repository includes helper functions for data loading and processing, particularly for common datasets like MNIST and CIFAR-10:

```mermaid
flowchart TD
    A["Data Loading Helpers"] --> B["get_dataloaders_mnist()"]
    A --> C["get_dataloaders_cifar10()"]
    A --> D["UnNormalize Class"]
    
    B --> E["MNIST DataLoaders"]
    C --> F["CIFAR-10 DataLoaders"]
    D --> G["Reverses Normalization\nfor Visualization"]
```

These functions create standardized data loaders with support for validation splits, transformations, and batch processing:

Sources: [pytorch_ipynb/helper_data.py:29-148]()

## Conclusion

The training and evaluation components in the repository provide a comprehensive framework for developing, training, and assessing deep learning models. The dual support for both standard PyTorch and PyTorch Lightning approaches allows for flexibility in implementation while maintaining consistent evaluation metrics and techniques.

The specialized techniques like K-fold cross-validation and ordinal regression expand the toolkit for addressing specific challenges in model development and evaluation, making the repository a valuable resource for both standard and more specialized deep learning applications.

---

# Page: Cross-Validation Techniques

# Cross-Validation Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch-lightning_ipynb/kfold/baseline-light-cnn-mnist.ipynb](pytorch-lightning_ipynb/kfold/baseline-light-cnn-mnist.ipynb)
- [pytorch-lightning_ipynb/kfold/kfold-light-cnn-mnist.ipynb](pytorch-lightning_ipynb/kfold/kfold-light-cnn-mnist.ipynb)
- [pytorch_ipynb/kfold/baseline-cnn-mnist.ipynb](pytorch_ipynb/kfold/baseline-cnn-mnist.ipynb)
- [pytorch_ipynb/ordinal/polat2022_cement.ipynb](pytorch_ipynb/ordinal/polat2022_cement.ipynb)

</details>



This page explains how to implement cross-validation for deep learning models using PyTorch Lightning. Cross-validation is an essential technique for evaluating model performance, particularly when dealing with limited data. The examples focus on K-fold cross-validation implementation with convolutional neural networks.

For broader training and evaluation strategies, see [Training and Evaluation](#5).

## What is Cross-Validation?

Cross-validation is a resampling procedure used to evaluate machine learning models on a limited data sample. It provides an estimate of how the model is expected to perform on unseen data. Cross-validation techniques help address issues related to overfitting and selection bias, especially in scenarios where the amount of available data is limited.

### Why Use Cross-Validation?

- **Better model assessment**: Evaluates performance across multiple data subsets
- **Reduces overfitting**: Tests the model on different training/validation splits
- **More efficient use of data**: Makes better use of limited datasets by using all samples for both training and validation
- **More robust model selection**: Helps select models that generalize better to unseen data

## K-Fold Cross-Validation

K-fold cross-validation is one of the most common cross-validation techniques. In this approach, the dataset is divided into K equal parts (folds). The model is trained K times, each time using K-1 folds for training and the remaining fold for validation.

```mermaid
graph TD
    subgraph "K-Fold Cross-Validation Process"
        A["Dataset"] --> B["Split into K folds"]
        B --> C1["Fold 1 as validation\nRest as training"]
        B --> C2["Fold 2 as validation\nRest as training"]
        B --> C3["..."]
        B --> C4["Fold K as validation\nRest as training"]
        C1 --> D["Train model K times"]
        C2 --> D
        C3 --> D
        C4 --> D
        D --> E["Average performance\nacross K folds"]
    end
```

Sources: [pytorch-lightning_ipynb/kfold/kfold-light-cnn-mnist.ipynb](), [pytorch-lightning_ipynb/kfold/baseline-light-cnn-mnist.ipynb]()

## Implementing K-Fold Cross-Validation with PyTorch Lightning

PyTorch Lightning provides a structured approach to implementing deep learning models. For K-fold cross-validation, we can use the `pl_cross` library that integrates with PyTorch Lightning.

### Requirements and Setup

To implement K-fold cross-validation with PyTorch Lightning, you'll need:

- PyTorch
- PyTorch Lightning (version < 1.6.0)
- The `pl_cross` library

```mermaid
graph TD
    subgraph "Implementation Architecture"
        A["PyTorch Lightning Model\n(LightningModule)"] --> B["pl_cross Library\n(KFoldLoop)"]
        B --> C["Data Splitting\nand Fold Management"]
        C --> D["Model Training\non K-1 Folds"]
        D --> E["Validation\non Remaining Fold"]
        E --> F["Performance\nMeasurement"]
        F --> G["Average Results\nAcross All Folds"]
    end
```

Sources: [pytorch-lightning_ipynb/kfold/kfold-light-cnn-mnist.ipynb:135-147]()

### Installing pl_cross

First, you need to install the `pl_cross` library:

```python
import os
from git import Repo

if not os.path.exists("pl_cross"):
    Repo.clone_from("https://github.com/SkafteNicki/pl_cross.git", "pl_cross")
```

Sources: [pytorch-lightning_ipynb/kfold/kfold-light-cnn-mnist.ipynb:141-147]()

**Note**: The `pl_cross` library currently only supports PyTorch Lightning < 1.6.0. If you have a newer version, you'll need to downgrade:

```python
#!pip install pytorch-lightning==1.5.10
```

Sources: [pytorch-lightning_ipynb/kfold/kfold-light-cnn-mnist.ipynb:42]()

## Example: K-Fold Cross-Validation with CNN on MNIST

Let's examine a practical example of implementing K-fold cross-validation for a convolutional neural network on the MNIST dataset.

### Model Definition

First, we define a CNN model using PyTorch Lightning's `LightningModule`:

```mermaid
classDiagram
    class LitMNIST {
        +__init__(self, model_hparams, optimizer_name, optimizer_hparams)
        +forward(self, x)
        +training_step(self, batch, batch_idx)
        +validation_step(self, batch, batch_idx)
        +test_step(self, batch, batch_idx)
        +configure_optimizers()
    }
    class CNN {
        +conv1
        +conv2
        +fc1
        +fc2
        +forward(self, x)
    }
    LitMNIST --> CNN : uses
```

Sources: [pytorch-lightning_ipynb/kfold/baseline-light-cnn-mnist.ipynb:209-297](), [pytorch-lightning_ipynb/kfold/kfold-light-cnn-mnist.ipynb:277-340]()

### Setting Up K-Fold Cross-Validation

The key difference between the baseline implementation and the K-fold implementation is in how we set up the training:

```python
# Import the KFoldLoop from pl_cross
from pl_cross.loops import KFoldLoop

# Define the number of folds
num_folds = 5

# Create a PyTorch Lightning Trainer with the KFoldLoop
trainer = pl.Trainer(
    max_epochs=NUM_EPOCHS,
    callbacks=[summary_callback],
    gpus=torch.cuda.device_count(),
    fit_loop=KFoldLoop(num_folds),
    log_every_n_steps=1,
)
```

Sources: [pytorch-lightning_ipynb/kfold/kfold-light-cnn-mnist.ipynb:361-371]()

### Data Preparation

The data preparation for K-fold cross-validation is different from standard training. Instead of splitting the data into separate training and validation sets, we prepare a single dataset that will be split into K folds by the `KFoldLoop`:

```python
# Combine the training and validation datasets for K-fold
full_train_set = ConcatDataset([train_set, val_set])

# Create a DataLoader for the combined dataset
full_train_loader = DataLoader(
    dataset=full_train_set,
    batch_size=BATCH_SIZE,
    num_workers=4,
)
```

Sources: [pytorch-lightning_ipynb/kfold/kfold-light-cnn-mnist.ipynb:344-357]()

### Training with K-Fold

Once we have set up the `KFoldLoop` and prepared the data, we can train the model:

```python
# Train the model with K-fold cross-validation
trainer.fit(model, full_train_loader)
```

Sources: [pytorch-lightning_ipynb/kfold/kfold-light-cnn-mnist.ipynb:373-373]()

The `KFoldLoop` will automatically handle:
1. Splitting the data into K folds
2. Training the model K times, each time using K-1 folds for training and the remaining fold for validation
3. Calculating the average performance across all folds

### Evaluating Results

After training with K-fold cross-validation, you can evaluate the model on a separate test set:

```python
# Evaluate the model on the test set
trainer.test(model, test_loader)
```

Sources: [pytorch-lightning_ipynb/kfold/kfold-light-cnn-mnist.ipynb:466-467]()

## Comparison: Baseline vs. K-Fold Implementation

To understand the benefits of K-fold cross-validation, it's useful to compare it with a baseline implementation that uses a single train/validation split.

### Architecture Differences

```mermaid
graph TD
    subgraph "Baseline Approach"
        A1["Training Data (55,000 samples)"] --> B1["Train Model"]
        C1["Validation Data (5,000 samples)"] --> D1["Validate Model"]
        B1 --> E1["Final Model"]
        D1 --> E1
        E1 --> F1["Test Model"]
    end
    
    subgraph "K-Fold Approach (K=5)"
        A2["All Training Data (60,000 samples)"] --> B2["Split into 5 Folds"]
        B2 --> C2["5 Training Iterations\nEach using 4/5 of data for training\nand 1/5 for validation"]
        C2 --> D2["Average Performance\nAcross 5 Folds"]
        D2 --> E2["Final Model"]
        E2 --> F2["Test Model"]
    end
```

Sources: [pytorch-lightning_ipynb/kfold/baseline-light-cnn-mnist.ipynb:160-186](), [pytorch-lightning_ipynb/kfold/kfold-light-cnn-mnist.ipynb:344-373]()

### Key Differences

| Aspect | Baseline Approach | K-Fold Approach |
|--------|-------------------|-----------------|
| Data Usage | Uses a fixed train/validation split | Uses all available data for both training and validation |
| Training Iterations | Trains once | Trains K times (once for each fold) |
| Model Evaluation | Evaluates on a single validation set | Evaluates across K different validation sets |
| Robustness | Less robust to data splitting variations | More robust as it tests on multiple data splits |
| Computational Cost | Lower (trains once) | Higher (trains K times) |

Sources: [pytorch-lightning_ipynb/kfold/baseline-light-cnn-mnist.ipynb](), [pytorch-lightning_ipynb/kfold/kfold-light-cnn-mnist.ipynb]()

## Best Practices for K-Fold Cross-Validation

When implementing K-fold cross-validation for deep learning models, consider the following best practices:

### Choosing the Right K Value

- **Standard choice**: K=5 or K=10 is common in practice
- **Small datasets**: Larger K (e.g., K=10) provides more training data per fold
- **Large datasets**: Smaller K (e.g., K=5) reduces computational cost

### Data Stratification

For classification problems with imbalanced classes, consider using stratified K-fold cross-validation, which preserves the class distribution in each fold.

### Computational Considerations

K-fold cross-validation requires training K models, which can be computationally expensive for deep learning models. Consider these strategies:

- Use smaller K for very large datasets or complex models
- Employ early stopping to reduce training time
- Utilize distributed training to parallelize the process
- Start with simpler models for initial experiments

### Performance Reporting

When reporting results from K-fold cross-validation:

- Report the mean performance across all folds
- Include the standard deviation to show the variability
- Be cautious about selecting the "best" model from cross-validation as it may lead to overoptimistic estimates

## Conclusion

K-fold cross-validation is a powerful technique for evaluating deep learning models, especially when dealing with limited data. PyTorch Lightning, combined with the `pl_cross` library, provides a structured and efficient way to implement K-fold cross-validation for neural networks.

By using K-fold cross-validation, you can obtain more reliable estimates of model performance and build models that generalize better to unseen data. However, it's important to consider the increased computational cost and choose appropriate values of K based on your dataset size and computational resources.

Sources: [pytorch-lightning_ipynb/kfold/kfold-light-cnn-mnist.ipynb](), [pytorch-lightning_ipynb/kfold/baseline-light-cnn-mnist.ipynb](), [pytorch_ipynb/kfold/baseline-cnn-mnist.ipynb]()

---

# Page: Data Augmentation

# Data Augmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch-lightning_ipynb/data-augmentation/autoaugment/helper_utilities.py](pytorch-lightning_ipynb/data-augmentation/autoaugment/helper_utilities.py)
- [pytorch-lightning_ipynb/data-augmentation/autoaugment/with-autoaugment.ipynb](pytorch-lightning_ipynb/data-augmentation/autoaugment/with-autoaugment.ipynb)
- [pytorch-lightning_ipynb/data-augmentation/autoaugment/with-trivialaugment.ipynb](pytorch-lightning_ipynb/data-augmentation/autoaugment/with-trivialaugment.ipynb)
- [pytorch-lightning_ipynb/data-augmentation/autoaugment/without-augmentation.ipynb](pytorch-lightning_ipynb/data-augmentation/autoaugment/without-augmentation.ipynb)

</details>



## Overview

This document covers the data augmentation techniques implemented in the deeplearning-models repository with PyTorch Lightning. Data augmentation artificially expands a training dataset by creating modified versions of existing data through various transformations. This section specifically focuses on AutoAugment and TrivialAugment implementations for image classification tasks, primarily demonstrated with the CIFAR-10 dataset.

## Data Augmentation in Deep Learning

Data augmentation is a strategy that enables practitioners to significantly increase the diversity of data available for training models, without actually collecting new data. This technique helps reduce overfitting, improves model generalization, and makes models more robust to variations in real-world data.

```mermaid
graph TD
    A["Original Training Dataset"]
    B["Augmented Dataset"]
    C["Deep Learning Model"]
    D["Improved Model Generalization"]
    
    A -->|"Apply Augmentation"| B
    B -->|"Train Model"| C
    C --> D
    
    subgraph "Common Augmentations"
        E["Geometric Transformations"]
        F["Color Space Transformations"]
        G["Random Erasing"]
        H["Mixing Images"]
    end
    
    E -.-> B
    F -.-> B
    G -.-> B
    H -.-> B
```

Sources: 
- [pytorch-lightning_ipynb/data-augmentation/autoaugment/with-autoaugment.ipynb:16-27]()
- [pytorch-lightning_ipynb/data-augmentation/autoaugment/with-trivialaugment.ipynb:16-28]()

## Advanced Augmentation Techniques

### AutoAugment

AutoAugment is a data augmentation technique that automatically searches for improved data augmentation policies. Instead of manually designing augmentation strategies, AutoAugment uses reinforcement learning to find the optimal augmentation policy from a discrete search space of policies.

The repository implements AutoAugment using the built-in torchvision transforms:

```mermaid
graph LR
    A["AutoAugmentPolicy.CIFAR10"] --> B["transforms.AutoAugment"]
    B --> C["Cifar10DataModule"]
    C --> D["LightningModel Training"]
    
    subgraph "Implementation in Repository"
        B
        C
        D
    end
```

Sources:
- [pytorch-lightning_ipynb/data-augmentation/autoaugment/with-autoaugment.ipynb:91-98]()
- [pytorch-lightning_ipynb/data-augmentation/autoaugment/with-autoaugment.ipynb:22-26]()

### TrivialAugment

TrivialAugment is a simpler but highly effective augmentation approach that randomly selects a single augmentation operation and its magnitude for each image. Despite its simplicity, TrivialAugment often achieves state-of-the-art performance without complex policy learning.

The repository implements TrivialAugment using torchvision's TrivialAugmentWide:

```mermaid
graph LR
    A["Image"] --> B["transforms.TrivialAugmentWide"]
    B --> C["Cifar10DataModule"]
    C --> D["LightningModel Training"]
    
    subgraph "Implementation in Repository"
        B
        C
        D
    end
```

Sources:
- [pytorch-lightning_ipynb/data-augmentation/autoaugment/with-trivialaugment.ipynb:92-98]()
- [pytorch-lightning_ipynb/data-augmentation/autoaugment/with-trivialaugment.ipynb:23-27]()

## Implementation Architecture

The data augmentation implementation in the repository uses PyTorch Lightning's modular approach to integrate augmentation techniques with the training pipeline.

```mermaid
graph TD
    A["torchvision.transforms"] --> B["train_transform Pipeline"]
    B --> C["Cifar10DataModule"]
    C --> D["LightningModel"]
    D --> E["PyTorch Lightning Trainer"]
    
    subgraph "Data Augmentation Flow"
        A
        B
        F["Original Image"] --> B
        B --> G["Augmented Image"]
    end
    
    subgraph "Training Pipeline"
        C
        D
        E
    end
```

Sources:
- [pytorch-lightning_ipynb/data-augmentation/autoaugment/helper_utilities.py:63-141]()
- [pytorch-lightning_ipynb/data-augmentation/autoaugment/with-autoaugment.ipynb:91-105]()
- [pytorch-lightning_ipynb/data-augmentation/autoaugment/with-trivialaugment.ipynb:92-106]()

## Code Components

### Cifar10DataModule

The `Cifar10DataModule` class is central to the data augmentation implementation. It inherits from PyTorch Lightning's `LightningDataModule` and handles the application of transformations to the CIFAR-10 dataset.

Key features:
- Accepts custom transformations through the `train_transform` parameter
- Automatically applies transforms during data loading
- Splits the dataset into training, validation, and test sets

```mermaid
classDiagram
    class Cifar10DataModule {
        +batch_size: int
        +data_path: str
        +num_workers: int
        +height_width: tuple
        +train_transform: transforms
        +test_transform: transforms
        +prepare_data()
        +setup(stage)
        +train_dataloader()
        +val_dataloader()
        +test_dataloader()
    }
    
    Cifar10DataModule --|> LightningDataModule
```

Sources:
- [pytorch-lightning_ipynb/data-augmentation/autoaugment/helper_utilities.py:63-141]()

### Transformation Configuration

The transformation configuration involves creating a composition of transformations using `transforms.Compose`. For AutoAugment and TrivialAugment, the transformation pipeline typically consists of:

1. Resizing images to a consistent size (32×32 for CIFAR-10)
2. Applying the augmentation technique (AutoAugment or TrivialAugment)
3. Converting the images to tensors

Example for AutoAugment:

```python
train_transform = transforms.Compose(
    [
        transforms.Resize(32),
        transforms.AutoAugment(transforms.autoaugment.AutoAugmentPolicy.CIFAR10),
        transforms.ToTensor(),
    ]
)
```

Example for TrivialAugment:

```python
train_transform = transforms.Compose(
    [
        transforms.Resize(32),
        transforms.TrivialAugmentWide(),
        transforms.ToTensor(),
    ]
)
```

Sources:
- [pytorch-lightning_ipynb/data-augmentation/autoaugment/with-autoaugment.ipynb:91-98]()
- [pytorch-lightning_ipynb/data-augmentation/autoaugment/with-trivialaugment.ipynb:92-98]()

### Lightning Model

The `LightningModel` class provides the model architecture and training logic. While not directly related to data augmentation, it benefits from the augmented data provided by the data module.

Key features:
- Wraps a PyTorch model (typically ResNet for the examples)
- Handles training, validation, and test steps
- Tracks metrics like accuracy

Sources:
- [pytorch-lightning_ipynb/data-augmentation/autoaugment/helper_utilities.py:12-60]()

## Using Data Augmentation

### Implementation Steps

To use data augmentation in your own projects based on this repository, follow these steps:

1. Define your augmentation pipeline using torchvision transforms
2. Create a data module instance with your augmentation pipeline
3. Initialize a Lightning model
4. Train the model using Lightning's Trainer

Example:

```python
# 1. Define augmentation pipeline
train_transform = transforms.Compose(
    [
        transforms.Resize(32),
        transforms.AutoAugment(transforms.autoaugment.AutoAugmentPolicy.CIFAR10),
        transforms.ToTensor(),
    ]
)

# 2. Create data module
dm = Cifar10DataModule(
    height_width=(32, 32),
    batch_size=256, 
    train_transform=train_transform, 
    num_workers=4
)

# 3. Initialize model
model = LightningModel(
    model=torchvision.models.resnet18(num_classes=10),
    learning_rate=0.001
)

# 4. Train model
trainer = L.Trainer(max_epochs=50)
trainer.fit(model, dm)
```

Sources:
- [pytorch-lightning_ipynb/data-augmentation/autoaugment/with-autoaugment.ipynb:91-105]()

## Comparison of Augmentation Techniques

The repository provides implementations of both AutoAugment and TrivialAugment to allow comparison of their effectiveness. The notebooks are designed to train models with identical architectures but different augmentation strategies to evaluate their impact on model performance.

### Advantages of Different Techniques

| Technique | Advantages | Disadvantages |
|-----------|------------|---------------|
| No Augmentation | Simple implementation, faster training | Lower generalization, more prone to overfitting |
| AutoAugment | Strong performance, well-suited for specific datasets | Complex policy search, computationally intensive to derive optimal policies |
| TrivialAugment | Simple implementation, competitive performance, no policy learning required | May not be optimal for all datasets |

Sources:
- [pytorch-lightning_ipynb/data-augmentation/autoaugment/with-autoaugment.ipynb:16-27]()
- [pytorch-lightning_ipynb/data-augmentation/autoaugment/with-trivialaugment.ipynb:16-28]()

## Best Practices

When using data augmentation in your deep learning projects:

1. **Choose appropriate transformations**: Different datasets benefit from different types of augmentations. Image classification tasks often benefit from geometric and color transformations.

2. **Maintain semantic content**: Ensure augmentations preserve the semantic meaning of the data. For example, vertical flips might be appropriate for satellite images but not for natural images with a clear up-down orientation.

3. **Use a validation set**: Always evaluate your model on non-augmented validation data to ensure performance improvements are genuine.

4. **Experiment with different techniques**: Try both simple augmentations and more complex approaches like AutoAugment or TrivialAugment to find what works best for your specific task.

5. **Balance augmentation intensity**: Too aggressive augmentation can harm performance by creating unrealistic training samples.

## Additional Resources

For more information, refer to the following resources referenced in the repository code:

- AutoAugment paper: [AutoAugment: Learning Augmentation Policies from Data](https://arxiv.org/abs/1805.09501)
- TrivialAugment paper: [TrivialAugment: Tuning-free Yet State-of-the-Art Data Augmentation](https://arxiv.org/abs/2103.10158)
- PyTorch documentation: [transforms.AutoAugment](https://pytorch.org/vision/main/generated/torchvision.transforms.AutoAugment.html)
- PyTorch documentation: [transforms.TrivialAugmentWide](https://pytorch.org/vision/main/generated/torchvision.transforms.TrivialAugmentWide.html)

Sources:
- [pytorch-lightning_ipynb/data-augmentation/autoaugment/with-autoaugment.ipynb:16-27]()
- [pytorch-lightning_ipynb/data-augmentation/autoaugment/with-trivialaugment.ipynb:16-28]()

---

# Page: Model Optimization and Benchmarking

# Model Optimization and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch_ipynb/mechanics/deterministic_benchmark.ipynb](pytorch_ipynb/mechanics/deterministic_benchmark.ipynb)
- [pytorch_ipynb/mechanics/deterministic_benchmark_utils.py](pytorch_ipynb/mechanics/deterministic_benchmark_utils.py)
- [pytorch_ipynb/mechanics/figures/gradient-checkpointing-1.png](pytorch_ipynb/mechanics/figures/gradient-checkpointing-1.png)
- [pytorch_ipynb/mechanics/figures/gradient-checkpointing-2.png](pytorch_ipynb/mechanics/figures/gradient-checkpointing-2.png)
- [pytorch_ipynb/mechanics/figures/gradient-checkpointing-3.png](pytorch_ipynb/mechanics/figures/gradient-checkpointing-3.png)
- [pytorch_ipynb/mechanics/gradient-checkpointing-nin.ipynb](pytorch_ipynb/mechanics/gradient-checkpointing-nin.ipynb)

</details>



This page documents optimization techniques and benchmarking methodologies used in the deeplearning-models repository. It focuses on achieving reproducible results through deterministic behavior and optimizing memory usage through gradient checkpointing. For information about cross-validation techniques, see [Cross-Validation Techniques](#5.1), and for data augmentation approaches, see [Data Augmentation](#5.2).

## Achieving Reproducible Results

Ensuring reproducible results in deep learning experiments is crucial for research validity and debugging. PyTorch offers several mechanisms to control randomness and ensure deterministic behavior.

### Setting Random Seeds

Setting random seeds ensures that the same "random" numbers are generated for weight initialization, data shuffling, and other stochastic processes.

```python
def set_all_seeds(seed):
    os.environ["PL_GLOBAL_SEED"] = str(seed)
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
```

### Configuring Deterministic Behavior

Beyond setting random seeds, we need to configure PyTorch and cuDNN for deterministic operation:

```python
def set_deterministic():
    if torch.cuda.is_available():
        torch.backends.cudnn.benchmark = False
        torch.backends.cudnn.deterministic = True
    torch.set_deterministic(True)
```

The `torch.backends.cudnn.benchmark = False` prevents cuDNN from benchmarking multiple convolution algorithms and selecting the fastest one, which can introduce non-determinism.

Setting `torch.backends.cudnn.deterministic = True` makes cuDNN use deterministic algorithms, and `torch.set_deterministic(True)` ensures other PyTorch operations follow deterministic implementations.

Sources: [pytorch_ipynb/mechanics/deterministic_benchmark.ipynb:75-86](), [pytorch_ipynb/mechanics/deterministic_benchmark.ipynb:103-113]()

## Deterministic Behavior and Performance Impact

### Benchmarking Framework

The repository includes benchmarking code to measure the performance impact of enabling deterministic behavior.

**Benchmark Strategy Diagram:**

```mermaid
flowchart TD
    A["Setup Experiment"]
    B["Non-Deterministic Run"]
    C["Deterministic Run"]
    D["Compare Results"]
    E["Analyze Trade-offs"]

    A --> B
    A --> C
    B --> D
    C --> D
    D --> E

    subgraph "Non-Deterministic Setup"
    B1["set_all_seeds(random_seed)"]
    B2["Normal Training Flow"]
    B3["Record Time & Accuracy"]
    B1 --> B2 --> B3
    end

    subgraph "Deterministic Setup"
    C1["set_all_seeds(random_seed)"]
    C2["set_deterministic()"]
    C3["Deterministic Training Flow"]
    C4["Record Time & Accuracy"]
    C1 --> C2 --> C3 --> C4
    end
```

Sources: [pytorch_ipynb/mechanics/deterministic_benchmark.ipynb:119-127](), [pytorch_ipynb/mechanics/deterministic_benchmark.ipynb:193-195](), [pytorch_ipynb/mechanics/deterministic_benchmark.ipynb:532-541]()

### Performance Comparison

The benchmark uses a ResNet-101 model trained on CIFAR-10 to compare training time and accuracy between deterministic and non-deterministic modes.

| Mode | Training Time | Final Validation Accuracy |
|------|---------------|---------------------------|
| Non-Deterministic | ~61.16 min | 73.12% |
| Deterministic | ~61.35 min | 72.62% |

While the training times are comparable in this specific case, the deterministic mode often leads to slightly slower training due to restrictions on algorithm selection. The specific slowdown varies by architecture, hardware, and batch size.

Sources: [pytorch_ipynb/mechanics/deterministic_benchmark.ipynb:516-518](), [pytorch_ipynb/mechanics/deterministic_benchmark.ipynb:865-867]()

## Memory Optimization with Gradient Checkpointing

Gradient checkpointing is a technique that trades computation for memory, allowing the training of larger models that would otherwise exceed GPU memory limitations.

### Backpropagation Approaches

**Backpropagation Approaches Comparison:**

```mermaid
flowchart TD
    subgraph "Backpropagation Approaches"
        A["Vanilla Backpropagation"]
        B["Low-Memory Backpropagation"]
        C["Gradient Checkpointing"]
        
        A -->|"Memory: O(n)"| D["Store all intermediate activations\nduring forward pass"]
        B -->|"Memory: O(1)"| E["Recompute all activations\nduring backward pass"]
        C -->|"Memory: O(√n)"| F["Store some checkpoints, recompute\nothers during backward pass"]
    end
    
    subgraph "Memory vs Computation Trade-off"
        D -->|"Fast computation\nHigh memory usage"| G["Standard approach"]
        E -->|"Slow computation\nMinimal memory usage"| H["Last resort option"]
        F -->|"Balanced approach"| I["Practical compromise"]
    end
```

1. **Vanilla Backpropagation**: The standard approach stores all intermediate activations from the forward pass. Memory requirement grows linearly with the number of layers.

2. **Low-Memory Backpropagation**: Recomputes the forward pass at each step of the backward pass. Minimal memory footprint but significantly more computation.

3. **Gradient Checkpointing**: A compromise that designates specific nodes as checkpoints to save and others to recompute. The optimal strategy saves every √n-th node as a checkpoint.

Sources: [pytorch_ipynb/mechanics/gradient-checkpointing-nin.ipynb:82-100]()

### PyTorch Implementation

PyTorch provides a built-in `checkpoint` function in the `torch.utils.checkpoint` module:

```python
from torch.utils.checkpoint import checkpoint_sequential

# Wrap sequential model with checkpointing
def create_checkpointed_model(model, segments):
    return checkpoint_sequential(model, segments)
```

The `checkpoint_sequential` function divides the model into segments and applies checkpointing to each segment, reducing memory usage at the cost of additional forward pass computations.

**Memory-Performance Impact:**

- Allows models 4-10x larger than would normally fit in GPU memory
- Additional computation increases training time
- Optimal when GPU memory is the limiting factor and cannot be mitigated by reducing batch size

Sources: [pytorch_ipynb/mechanics/gradient-checkpointing-nin.ipynb:96-104]()

## Implementation Architecture

**Deterministic Behavior Implementation:**

```mermaid
classDiagram
    class "Training Pipeline" {
        +setup_deterministic()
        +train_model()
        +evaluate_model()
    }
    
    class "set_all_seeds()" {
        +random.seed()
        +np.random.seed()
        +torch.manual_seed()
        +torch.cuda.manual_seed_all()
    }
    
    class "set_deterministic()" {
        +torch.backends.cudnn.benchmark = False
        +torch.backends.cudnn.deterministic = True
        +torch.set_deterministic(True)
    }
    
    class "Deterministic Components" {
        +Weight initialization
        +Data shuffling
        +Algorithm selection
    }
    
    "Training Pipeline" --> "set_all_seeds()"
    "Training Pipeline" --> "set_deterministic()"
    "set_all_seeds()" --> "Deterministic Components"
    "set_deterministic()" --> "Deterministic Components"
```

**Gradient Checkpointing Integration:**

```mermaid
flowchart LR
    subgraph "Forward Pass"
        A["Input Data"] --> B["Network Layers"]
        B --> C["Save Checkpoints\nat Strategic Points"]
        C --> D["Output/Loss"]
    end
    
    subgraph "Backward Pass"
        E["Gradients from Loss"] --> F["Backward through Last Segment"]
        F --> G["Recompute Forward for\nIntermediate Segments"]
        G --> H["Complete Backpropagation"]
    end
    
    D --> E
    
    subgraph "PyTorch Implementation"
        I["torch.utils.checkpoint.checkpoint()"]
        J["checkpoint_sequential()"]
    end
    
    I -.-> B
    J -.-> C
```

Sources: [pytorch_ipynb/mechanics/deterministic_benchmark.ipynb:75-113](), [pytorch_ipynb/mechanics/gradient-checkpointing-nin.ipynb:82-104]()

## Best Practices

### When to Use Deterministic Mode

- During research when reproducibility is critical
- When debugging model behavior
- For final model evaluation and comparison
- When publishing research results

### When to Use Gradient Checkpointing

- When working with large models that exceed GPU memory
- When batch size is already reduced to minimum useful size
- When training time is less critical than enabling larger models
- For models with many layers where memory is a bottleneck

### Performance vs. Reproducibility Trade-offs

| Requirement | Recommended Configuration | Impact |
|-------------|---------------------------|--------|
| Maximum Speed | `cudnn.benchmark=True`, non-deterministic | Fastest training, non-reproducible results |
| Balanced | `cudnn.benchmark=True`, set seeds only | Good speed, partially reproducible |
| Full Reproducibility | `cudnn.deterministic=True`, set seeds, `set_deterministic()` | Slower training, fully reproducible |

### Memory vs. Computation Trade-offs

| Requirement | Approach | Impact |
|-------------|----------|--------|
| Fast Training, High Memory | Standard backpropagation | Requires more GPU memory |
| Balanced | Gradient checkpointing | Moderate memory usage, moderate computation increase |
| Minimal Memory | Low-memory backpropagation | Highest computation cost, lowest memory usage |

Sources: [pytorch_ipynb/mechanics/deterministic_benchmark.ipynb:46-57](), [pytorch_ipynb/mechanics/gradient-checkpointing-nin.ipynb:76-104]()

## Conclusion

Model optimization and benchmarking are essential aspects of deep learning research and development. Deterministic behavior ensures reproducibility at a small performance cost, while gradient checkpointing enables training larger models by trading computation for memory. Understanding these trade-offs helps in selecting the appropriate optimization strategy for specific model architectures and hardware constraints.

---

# Page: Ordinal Regression

# Ordinal Regression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch_ipynb/ordinal/CORAL_cement.ipynb](pytorch_ipynb/ordinal/CORAL_cement.ipynb)
- [pytorch_ipynb/ordinal/CORN_cement.ipynb](pytorch_ipynb/ordinal/CORN_cement.ipynb)
- [pytorch_ipynb/ordinal/beckham2016_cement.ipynb](pytorch_ipynb/ordinal/beckham2016_cement.ipynb)

</details>



Ordinal regression is a type of supervised learning problem where the goal is to predict labels from an ordered set of categories. Unlike standard classification, these categories have a meaningful order relationship (like ratings from 1-5 stars). Unlike regression, the outcomes are discrete with no assumption about equal distances between categories.

This page documents three different approaches to ordinal regression implemented in the repository: CORAL, CORN, and Beckham's method. All three implementations demonstrate these techniques using the cement strength dataset, which contains 5 ordinal classes (0-4) representing different strength levels.

## Ordinal Regression Overview

In ordinal regression, we address prediction problems where the target variable represents ordered categories. Common examples include:
- Rating predictions (1-5 stars)
- Education levels (elementary, middle, high school, college)
- Disease severity (mild, moderate, severe)

Unlike regular multi-class classification, which ignores the ordering between classes, ordinal regression methods explicitly model the ordered nature of the target variable.

## Implementation Workflow

All three ordinal regression approaches in the repository follow a similar workflow pattern:

```mermaid
graph TD
    A["Data Loading & Preparation"] --> B["Train-Test Split"]
    B --> C["Feature Standardization"]
    C --> D["Model Creation"]
    D --> E["Model Training"]
    E --> F["Evaluation (MAE, MSE)"]
    
    D --> D1["CORAL Model"]
    D --> D2["CORN Model"]
    D --> D3["Beckham Model"]
    
    D1 --> E1["coral_loss"]
    D2 --> E2["corn_loss"]
    D3 --> E3["squared_error"]
```

Sources: [pytorch_ipynb/ordinal/CORAL_cement.ipynb:27-118](), [pytorch_ipynb/ordinal/CORN_cement.ipynb:26-117](), [pytorch_ipynb/ordinal/beckham2016_cement.ipynb:25-118]()

## CORAL Approach

CORAL (Consistent Rank Logits) was proposed by Cao, Mirjalili, and Raschka (2020) and extends binary classification to handle ordinal regression.

### CORAL Architecture

```mermaid
graph LR
    A["Input"] --> B["MLP Hidden Layers"]
    B --> C["CoralLayer"]
    C --> D["Sigmoid"]
    D --> E["proba_to_label"]
    E --> F["Ordinal Prediction"]
    
    subgraph "CoralLayer"
        CL1["Linear Weight"] --> CL2["Learnable Bias Vector"]
        CL2 --> CL3["Rank-Consistent Logits"]
    end
```

Sources: [pytorch_ipynb/ordinal/CORAL_cement.ipynb:241-356]()

### CORAL Implementation

The key components of CORAL are:

1. **CoralLayer**: A specialized output layer that replaces the standard linear layer:

```python
class CoralLayer(torch.nn.Module):
    def __init__(self, size_in, num_classes, preinit_bias=True):
        super().__init__()
        self.size_in, self.size_out = size_in, 1
        self.coral_weights = torch.nn.Linear(self.size_in, 1, bias=False)
        if preinit_bias:
            self.coral_bias = torch.nn.Parameter(
                torch.arange(num_classes - 1, 0, -1).float() / (num_classes-1))
        else:
            self.coral_bias = torch.nn.Parameter(
                torch.zeros(num_classes-1).float())

    def forward(self, x):
        return self.coral_weights(x) + self.coral_bias
```

2. **Training Process**:
   - Convert integer labels to "extended binary" format using `levels_from_labelbatch`
   - Apply the `coral_loss` function
   - Convert predictions back to ordinal labels using `proba_to_label`

Sources: [pytorch_ipynb/ordinal/CORAL_cement.ipynb:267-321](), [pytorch_ipynb/ordinal/CORAL_cement.ipynb:458-490]()

## CORN Approach

CORN (Conditional Ordinal Regression Neural Network) was proposed by Shi, Cao, and Raschka and uses conditional probabilities with the chain rule to model ordinal relationships.

### CORN Architecture

```mermaid
graph LR
    A["Input"] --> B["MLP Hidden Layers"]
    B --> C["Linear Layer with num_classes-1 outputs"]
    C --> D["Sigmoid"]
    D --> E["corn_label_from_logits"]
    E --> F["Ordinal Prediction"]
    
    subgraph "CORN Probability Model"
        CP1["Binary Tasks"] --> CP2["Conditional Probabilities"]
        CP2 --> CP3["Chain Rule Product"]
    end
```

Sources: [pytorch_ipynb/ordinal/CORN_cement.ipynb:239-290]()

### CORN Implementation

The key components of CORN are:

1. **Output Layer**: A standard linear layer with `num_classes-1` outputs:

```python
class MLP(torch.nn.Module):
    def __init__(self, in_features, num_classes, num_hidden_1=300, num_hidden_2=300):
        super().__init__()
        
        self.my_network = torch.nn.Sequential(
            # Hidden layers...
            
            ### Specify CORN layer
            torch.nn.Linear(num_hidden_2, (num_classes-1))
        )
                
    def forward(self, x):
        logits = self.my_network(x)
        return logits
```

2. **Training Process**:
   - Apply the specialized `corn_loss` function
   - Use `corn_label_from_logits` to convert predictions to ordinal labels

3. **Probability Calculation**:
   - Apply sigmoid to get conditional probabilities
   - Use cumulative product to apply the chain rule

Sources: [pytorch_ipynb/ordinal/CORN_cement.ipynb:254-289](), [pytorch_ipynb/ordinal/CORN_cement.ipynb:378-402](), [pytorch_ipynb/ordinal/CORN_cement.ipynb:491-546]()

## Beckham Approach

Beckham's approach, proposed by Beckham and Pal (2016), reformulates ordinal regression using a squared-error approach with a specialized parameter layer.

### Beckham Architecture

```mermaid
graph LR
    A["Input"] --> B["MLP Hidden Layers"]
    B --> C["Linear Layer with num_classes outputs"]
    C --> D["Softmax"]
    D --> E["Parameter 'a' Transformation"]
    E --> F["Ordinal Prediction"]
    
    subgraph "Beckham Prediction Flow"
        BP1["Softmax Probabilities"] --> BP2["Multiply by Parameter 'a'"]
        BP2 --> BP3["Sigmoid & Scale"] 
        BP3 --> BP4["Round to Integer"]
    end
```

Sources: [pytorch_ipynb/ordinal/beckham2016_cement.ipynb:254-294]()

### Beckham Implementation

The key components of Beckham's approach are:

1. **Parameter Layer**: An additional learnable parameter `a` used for predictions:

```python
class MLP(torch.nn.Module):
    def __init__(self, in_features, num_classes, num_hidden_1=300, num_hidden_2=300):
        super().__init__()
        
        self.num_classes = num_classes
        self.my_network = torch.nn.Sequential(
            # Hidden layers...
            
            # Output layer
            torch.nn.Linear(num_hidden_2, num_classes)
        )
        
        # Beckham 2016-specific parameter layer
        self.a = torch.nn.Parameter(torch.zeros(
            num_classes).float().normal_(0.0, 0.1).view(-1, 1))
```

2. **Prediction Functions**:

```python
def beckham_logits_to_predictions(logits, model, num_classes):
    probas = torch.softmax(logits, dim=1)
    predictions = ((num_classes-1)
                  * torch.sigmoid(probas.mm(model.a).view(-1)))
    return predictions

def beckham_logits_to_labels(logits, model, num_classes):
    predictions = beckham_logits_to_predictions(logits, model, num_classes)
    return torch.round(predictions).float()
```

Sources: [pytorch_ipynb/ordinal/beckham2016_cement.ipynb:254-294](), [pytorch_ipynb/ordinal/beckham2016_cement.ipynb:385-444]()

## Data Processing Pipeline

All three implementations use the same data processing workflow:

```mermaid
graph TD
    A["Load Cement Strength Dataset"] --> B["Standardize Features with StandardScaler"]
    B --> C["Split into Train/Test Sets"]
    C --> D["Create PyTorch Datasets"]
    D --> E["Create PyTorch DataLoaders"]
    E --> F["Train Ordinal Regression Model"]
```

Sources: [pytorch_ipynb/ordinal/CORAL_cement.ipynb:27-118](), [pytorch_ipynb/ordinal/CORN_cement.ipynb:26-117](), [pytorch_ipynb/ordinal/beckham2016_cement.ipynb:25-118]()

## Performance Comparison

The three approaches show different performance metrics on the cement strength dataset:

| Method  | Train MAE | Test MAE | Train MSE | Test MSE |
|---------|-----------|----------|-----------|----------|
| CORAL   | 0.28      | 0.36     | 0.29      | 0.38     |
| CORN    | 0.19      | 0.32     | 0.20      | 0.35     |
| Beckham | 0.66      | 0.69     | 0.85      | 0.89     |

Based on these results, CORN appears to perform the best on this dataset, followed by CORAL, with Beckham's approach showing higher error rates.

Sources: [pytorch_ipynb/ordinal/CORAL_cement.ipynb:557-564](), [pytorch_ipynb/ordinal/CORN_cement.ipynb:466-474](), [pytorch_ipynb/ordinal/beckham2016_cement.ipynb:485-495]()

## Evaluation Process

All three implementations use the same evaluation metrics - Mean Absolute Error (MAE) and Mean Squared Error (MSE):

```mermaid
graph LR
    A["Model Predictions"] --> B["Calculate |predicted - actual|"]
    B --> C["Average Over Dataset = MAE"]
    
    A --> D["Calculate (predicted - actual)²"]
    D --> E["Average Over Dataset = MSE"]
    
    subgraph "Evaluation Function"
        F["compute_mae_and_mse()"]
    end
```

Sources: [pytorch_ipynb/ordinal/CORAL_cement.ipynb:510-535](), [pytorch_ipynb/ordinal/CORN_cement.ipynb:422-445](), [pytorch_ipynb/ordinal/beckham2016_cement.ipynb:441-466]()

## Summary

The repository provides three different approaches to ordinal regression, each with its own advantages:

1. **CORAL**: Uses a specialized output layer and loss function based on extended binary classification
2. **CORN**: Applies conditional probabilities and the chain rule, achieving the best performance in the example
3. **Beckham**: Uses a squared-error reformulation with an additional parameter layer

These implementations serve as practical examples for tackling ordinal regression problems where the target variable has a natural ordering that should be preserved in the prediction model.