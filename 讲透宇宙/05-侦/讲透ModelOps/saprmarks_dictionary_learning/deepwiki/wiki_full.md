# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This wiki documents the Dictionary Learning system, a framework for training, evaluating, and using sparse autoencoders (SAEs) on neural network activations. The repository provides tools for interpretability research through dictionary learning on language model activations.

Sources: [README.md:1-5]()

## System Purpose

Dictionary Learning enables researchers and practitioners to train sparse autoencoders that can decompose neural network activations into interpretable features. The system supports multiple SAE architectures, training protocols, and evaluation metrics while integrating with the `nnsight` package for efficient extraction of neural network activations.

For detailed information on applications and use cases, see [Purpose and Applications](#1.1).

Sources: [README.md:1-5](), [README.md:54-67]()

## System Architecture Diagram

```mermaid
flowchart TD
    subgraph "External Components"
        NN["Language Models"]
        NNS["nnsight Package"]
    end

    subgraph "Core Components"
        AE["AutoEncoder Classes
        (dictionary.py)"]
        BUF["ActivationBuffer
        (buffer.py)"]
        TRAIN["Training Infrastructure
        (training.py)"]
        TR["Trainer Classes
        (trainers/*.py)"]
        EVAL["Evaluation Tools
        (evaluation.py)"]
    end

    subgraph "Utilities"
        DL["Pretrained Dictionary
        Downloader (*.sh)"]
        OPT["ConstrainedAdam
        Optimizer"]
    end

    NNS <-->|"Extract Activations"| NN
    NNS -->|"Feed Activations"| BUF
    BUF -->|"Batch Activations"| TRAIN
    TRAIN -->|"Configure & Use"| TR
    TR -->|"Update Weights"| AE
    AE -->|"Evaluate Performance"| EVAL
    DL -->|"Download"| AE
    OPT -->|"Optimize with Constraints"| TRAIN
```

Sources: [README.md:54-67](), [README.md:68-70]()

## Core Components

The Dictionary Learning system consists of several key components that work together:

1. **AutoEncoder Models**: Various sparse autoencoder architectures for dictionary learning.
2. **Trainer Classes**: Implement different training protocols for each autoencoder type.
3. **ActivationBuffer**: Manages neural network activations for efficient batch processing.
4. **Training Infrastructure**: Provides utilities for training SAEs with various configurations.
5. **Evaluation Tools**: Metrics and methods to assess dictionary performance.

For more detailed information about each component, see [System Architecture](#2).

Sources: [README.md:54-67](), [README.md:68-70]()

## Autoencoder Architectures and Trainers

The system supports multiple sparse autoencoder architectures, each paired with corresponding trainer classes that implement specialized training protocols:

```mermaid
classDiagram
    class "AutoEncoder" {
        +encode()
        +decode()
        +forward()
        +from_pretrained()
    }
    
    class "GatedAutoEncoder" {
        +encode()
        +decode()
        +forward()
    }
    
    class "AutoEncoderTopK" {
        +encode()
        +decode()
        +forward()
    }
    
    class "JumpReluAutoEncoder" {
        +encode()
        +decode()
        +forward()
        +from_pretrained()
    }
    
    class "StandardTrainer" {
        +train_step()
    }
    
    class "GatedSAETrainer" {
        +train_step()
    }
    
    class "TopKSAETrainer" {
        +train_step()
    }
    
    class "JumpReluTrainer" {
        +train_step()
    }
    
    "AutoEncoder" <-- "StandardTrainer" : trains
    "GatedAutoEncoder" <-- "GatedSAETrainer" : trains
    "AutoEncoderTopK" <-- "TopKSAETrainer" : trains
    "JumpReluAutoEncoder" <-- "JumpReluTrainer" : trains
```

Sources: [README.md:54-67]()

## Training and Usage Workflow

```mermaid
flowchart LR
    subgraph "Training Pipeline"
        direction TB
        D["Data Generator"]
        LM["Language Model"]
        AB["ActivationBuffer"]
        TS["trainSAE Function"]
        T["Trainer Classes"]
        SAE["Sparse Autoencoder"]
        
        D -->|"Generate Text"| LM
        LM -->|"Extract Activations"| AB
        AB -->|"Batch Activations"| TS
        TS -->|"Configure"| T
        T -->|"Update Weights"| SAE
    end
    
    subgraph "Usage Pipeline"
        direction TB
        ACT["Model Activations"]
        AE["Trained AutoEncoder"]
        FE["Feature Extraction"]
        RC["Reconstruction"]
        
        ACT -->|"encode()"| FE
        ACT -->|"forward()"| RC
        AE -->|"Apply"| FE
        AE -->|"Apply"| RC
    end
    
    SAE -->|"Save Dictionary"| AE
```

Sources: [README.md:72-121](), [README.md:16-36]()

## Core Features

| Feature | Description |
|---------|-------------|
| Multiple Architectures | Standard SAE, Gated SAE, TopK SAE, JumpReLU SAE |
| Training Protocols | Different training schemes for each architecture type |
| Neuron Resampling | Periodic resampling of dead neurons during training |
| Learning Rate Control | Warmup, decay, and customizable schedules |
| Sparsity Control | Adjustable penalties and p-annealing |
| Pretrained Dictionaries | Download and use dictionaries trained on popular models |
| Activation Normalization | Normalize activations for better hyperparameter transfer |
| Evaluation Metrics | MSE loss, L1/L0 sparsity, neuron activity, CE metrics |

For more detailed information about features, see [Key Features](#1.2).

Sources: [README.md:122-128](), [README.md:147-193]()

## Example Usage

Dictionary Learning supports two primary workflows:

1. **Using pretrained dictionaries** for feature extraction and analysis:
   ```python
   from dictionary_learning import AutoEncoder
   
   # Load pretrained dictionary
   ae = AutoEncoder.from_pretrained("path/to/dictionary/weights")
   
   # Extract features from activations
   features = ae.encode(activations)
   
   # Reconstruct activations
   reconstructed = ae.decode(features)
   ```

2. **Training custom dictionaries** on specific model components:
   ```python
   from dictionary_learning import ActivationBuffer, AutoEncoder
   from dictionary_learning.trainers import StandardTrainer
   from dictionary_learning.training import trainSAE
   
   # Setup activation buffer
   buffer = ActivationBuffer(
       data=text_generator,
       model=language_model,
       submodule=model_component,
       d_submodule=activation_dimension
   )
   
   # Configure trainer
   trainer_cfg = {
       "trainer": StandardTrainer,
       "dict_class": AutoEncoder,
       "activation_dim": activation_dimension,
       "dict_size": dictionary_size
   }
   
   # Train autoencoder
   ae = trainSAE(data=buffer, trainer_configs=[trainer_cfg])
   ```

For complete usage guides, see [Usage Guide](#3).

Sources: [README.md:16-36](), [README.md:72-121]()

---

# Page: Purpose and Applications

# Purpose and Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains the purpose of dictionary learning with sparse autoencoders (SAEs) and its applications in mechanistic interpretability research. For information about the specific capabilities and features of this system, see [Key Features](#1.2).

## Understanding Dictionary Learning

Dictionary learning in this context refers to the process of training sparse autoencoders to learn a set of basis vectors (a "dictionary") that can efficiently represent neural network activations while enforcing sparsity. This approach enables researchers to decompose complex neural representations into more interpretable components.

```mermaid
flowchart LR
    A["Neural Network Activations"] --> B["Sparse Autoencoder (SAE)"]
    B -->|"encoder()"| C["Sparse Features"]
    C -->|"decoder()"| D["Reconstructed Activations"]
    
    subgraph "Dictionary Learning"
        B
        C
        style B stroke-width:2px
    end
    
    subgraph "Interpretability"
        E["Feature Analysis"]
        F["Neuron Understanding"]
        G["Model Behavior Explanation"]
    end
    
    C --> E
    E --> F
    F --> G
```

Sources: [README.md:1-5](), [README.md:52-58]()

## Core Applications

The dictionary learning framework in this repository serves several key applications in the field of neural network interpretability:

### 1. Extracting Interpretable Features

Sparse autoencoders can uncover more human-interpretable features from the distributed representations in neural networks. These features often correspond to semantic concepts that can be more easily analyzed than the raw activations.

```mermaid
classDiagram
    class "Neural Network" {
        +forward()
        +generate_activations()
    }
    
    class "ActivationBuffer" {
        +sample_batch()
        +refresh()
    }
    
    class "AutoEncoder" {
        +encode()
        +decode()
        +forward()
    }
    
    class "InterpretableFeatures" {
        +monosemantic_units
        +polysemantic_units
        +concept_representation
    }
    
    "Neural Network" --> "ActivationBuffer" : provides activations
    "ActivationBuffer" --> "AutoEncoder" : feeds batches
    "AutoEncoder" --> "InterpretableFeatures" : extracts
```

Sources: [README.md:52-58](), [README.md:16-35]()

### 2. Mechanistic Interpretability Research

Dictionary learning with SAEs helps researchers:
- Identify monosemantic features (features corresponding to single concepts)
- Analyze how language models represent and process information
- Study whether neural networks form human-interpretable abstractions

### 3. Feature Attribution and Model Understanding

By learning sparse representations of neural activations, researchers can:
- Trace how specific concepts flow through neural networks
- Understand which features are important for particular model behaviors
- Detect potential biases or problematic patterns in model representations

## Practical Use Cases

The `dictionary_learning` repository provides practical functionality for several interpretability-related tasks:

| Use Case | Description | Implementation |
|----------|-------------|----------------|
| Feature Extraction | Extract sparse features from neural network activations | `ae.encode(activations)` |
| Activation Reconstruction | Reconstruct activations from learned features | `ae.decode(features)` |
| Model Intervention | Replace original activations with SAE reconstructions to study impact | Cross-entropy comparison between original and reconstructed outputs |
| Feature Analysis | Analyze sparsity patterns and feature importance | Evaluation metrics (MSE, L1, L0, etc.) |

Sources: [README.md:16-35](), [README.md:150-193]()

## Integration with Interpretability Workflows

The dictionaries trained with this repository can be integrated into broader interpretability research workflows:

```mermaid
flowchart TD
    A["Language Model"] -->|"Run Inference"| B["Collect Activations"]
    B -->|"Train SAE"| C["Dictionary Learning"]
    C -->|"AutoEncoder.encode()"| D["Extract Features"]
    
    D -->|"Analyze"| E["Feature Visualization"]
    D -->|"Study"| F["Feature Attribution"]
    D -->|"Evaluate"| G["SAE Bench Evaluation"]
    
    H["Trained Dictionary"] -->|"from_pretrained()"| I["Load Pretrained SAE"]
    I --> D
    
    C -->|"Save Model"| H
```

Sources: [README.md:5](), [README.md:16-35](), [README.md:132-147]()

## Comparison to Other Approaches

Dictionary learning with sparse autoencoders offers distinct advantages over other interpretability methods:

| Method | Advantages | Limitations |
|--------|------------|-------------|
| SAEs (This repo) | - Learns interpretable features<br>- Preserves functionality<br>- Supports different architectures | - Requires training<br>- Parameter tuning needed |
| Direct Neuron Analysis | - No additional training<br>- Direct access to model internals | - Features often polysemantic<br>- Less interpretable |
| Linear Probing | - Simpler methodology<br>- Less computationally intensive | - Less expressive<br>- May miss nonlinear relationships |

Sources: [README.md:52-67]()

## Research Applications

This repository has been used in or supports techniques described in several research papers:

1. Standard SAEs ([Bricken et al., 2023](https://transformer-circuits.pub/2023/monosemantic-features/index.html))
2. Gated SAEs ([Rajamanoharan et al., 2024](https://arxiv.org/abs/2404.16014))
3. Top-K SAEs ([Gao et al., 2024](https://arxiv.org/abs/2406.04093))
4. Batch Top-K SAEs ([Bussmann et al., 2024](https://arxiv.org/abs/2412.06410))
5. JumpReLU SAEs ([Rajamanoharan et al., 2024](https://arxiv.org/abs/2407.14435))

The implementations in this repository allow researchers to experiment with and compare these different techniques for their specific interpretability tasks.

Sources: [README.md:56-67]()

---

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page outlines the key features and capabilities of the dictionary learning system, focusing on the various autoencoder architectures, training protocols, and evaluation tools available in the repository. For an introduction to the overall purpose and applications of dictionary learning, see [Purpose and Applications](#1.1).

## Supported Autoencoder Architectures

The repository implements multiple sparse autoencoder architectures, each designed for different dictionary learning approaches:

| Architecture | Description | Paper Reference |
|--------------|-------------|----------------|
| `AutoEncoder` | Standard sparse autoencoder | Bricken et al., 2023 |
| `GatedAutoEncoder` | Includes gating mechanism for feature representation | Rajamanoharan et al., 2024 |
| `AutoEncoderTopK` | Uses top-k sparsity implementation | Gao et al., 2024 |
| `JumpReluAutoEncoder` | Implements jump ReLU activation | Rajamanoharan et al., 2024 |

### Autoencoder Class Hierarchy

```mermaid
classDiagram
    class "AutoEncoder" {
        +encode()
        +decode()
        +forward()
        +from_pretrained()
    }
    
    class "GatedAutoEncoder" {
        +encode()
        +decode()
        +forward()
    }
    
    class "AutoEncoderTopK" {
        +encode()
        +decode()
        +forward()
    }
    
    class "JumpReluAutoEncoder" {
        +encode()
        +decode()
        +forward()
        +from_pretrained()
    }
    
    "AutoEncoder" <|-- "GatedAutoEncoder"
    "AutoEncoder" <|-- "AutoEncoderTopK"
    "AutoEncoder" <|-- "JumpReluAutoEncoder"
```

Sources: [dictionary.py]()

## Training Infrastructure

### Specialized Trainer Classes

Each autoencoder architecture is paired with a corresponding trainer that implements the specific training protocol described in the literature:

| Trainer | Purpose | Associated Autoencoder |
|---------|---------|------------------------|
| `StandardTrainer` | Implements standard SAE training | `AutoEncoder` |
| `GatedSAETrainer` | Implements training for gated autoencoders | `GatedAutoEncoder` |
| `TopKSAETrainer` | Implements top-k sparsity training | `AutoEncoderTopK` |
| `BatchTopKSAETrainer` | Implements batch top-k training | `AutoEncoderTopK` |
| `JumpReluTrainer` | Implements training for jump ReLU autoencoders | `JumpReluAutoEncoder` |
| `PAnnealTrainer` | Extends `StandardTrainer` with p-annealing | `AutoEncoder` |
| `GatedAnnealTrainer` | Extends `GatedSAETrainer` with p-annealing | `GatedAutoEncoder` |

### Trainer Class Hierarchy

```mermaid
classDiagram
    class "Trainer" {
        +train_step()
    }
    
    class "StandardTrainer" {
        +train_step()
    }
    
    class "GatedSAETrainer" {
        +train_step()
    }
    
    class "TopKSAETrainer" {
        +train_step()
    }
    
    class "BatchTopKSAETrainer" {
        +train_step()
    }
    
    class "JumpReluTrainer" {
        +train_step()
    }
    
    class "PAnnealTrainer" {
        +train_step()
    }
    
    class "GatedAnnealTrainer" {
        +train_step()
    }
    
    "Trainer" <|-- "StandardTrainer"
    "Trainer" <|-- "GatedSAETrainer"
    "Trainer" <|-- "TopKSAETrainer"
    "Trainer" <|-- "BatchTopKSAETrainer"
    "Trainer" <|-- "JumpReluTrainer"
    "StandardTrainer" <|-- "PAnnealTrainer"
    "GatedSAETrainer" <|-- "GatedAnnealTrainer"
```

Sources: [trainers/standard.py](), [trainers/gdm.py](), [trainers/top_k.py](), [trainers/batch_top_k.py](), [trainers/jumprelu.py](), [trainers/p_anneal.py](), [trainers/gated_anneal.py]()

### ActivationBuffer System

The `ActivationBuffer` class is a key component that extracts, stores, and provides batched neural network activations for training.

```mermaid
flowchart LR
    A["Language Model\n(nnsight.LanguageModel)"] --> |"Extract activations"| B["ActivationBuffer"]
    C["Text Data Generator"] --> |"Feed strings"| A
    B --> |"Provide batched\nactivations"| D["trainSAE function"]
    B --> |"Refresh when\nhalf-depleted"| C
    E["Submodule\n(e.g. model.gpt_neox.layers[1].mlp)"] --> |"Specifies activation\nsource"| B
```

Sources: [buffer.py](), [README.md:68-70]()

## Advanced Training Features

The training system includes multiple advanced capabilities:

### Optimization and Learning Rate Features

| Feature | Description |
|---------|-------------|
| `ConstrainedAdam` optimizer | A variant of Adam that supports constraining the autoencoder's decoder weights to be norm 1 |
| Neuron resampling | Periodically resamples dead neurons according to the procedure in the literature |
| Learning rate warmup | Linear LR warmup at the start of training and after neuron resampling |
| Sparsity penalty warmup | Linear warmup applied to the sparsity penalty at the start of training |
| Learning rate decay | Linear LR decay from a specified point to the end of training |
| Activation normalization | Normalizes activations to have unit mean squared norm, with appropriate weight scaling |

Sources: [training.py](), [README.md:122-128]()

### Training Pipeline Flow

```mermaid
flowchart TD
    A["Language Model"] -->|"Extract Activations"| B["ActivationBuffer"]
    C["Dataset Generator"] -->|"Feed Text Data"| A
    B -->|"Batch Activations"| D["trainSAE Function"]
    E["Trainer Configs"] -->|"Configure"| D
    D -->|"Train via"| F["Appropriate Trainer\n(StandardTrainer, GatedSAETrainer, etc.)"]
    F -->|"Update"| G["AutoEncoder"]
    G -->|"Save"| H["Trained Dictionary"]
    I["ConstrainedAdam\nOptimizer"] -->|"Optimize with\nConstraints"| F
```

Sources: [training.py](), [README.md:72-121]()

## Evaluation Capabilities

The system provides comprehensive evaluation metrics for assessing dictionary quality:

| Metric | Description |
|--------|-------------|
| MSE loss | Average squared L2 distance between an activation and its reconstruction |
| L1 loss | A measure of the autoencoder's sparsity |
| L0 | Average number of features active above a random token |
| Percentage of neurons alive | Fraction of dictionary features active on at least one token out of a test set |
| CE diff | Difference in cross-entropy loss between original model and when using reconstructed activations |
| Percentage of CE loss recovered | Percentage of model's cross-entropy loss recovered when using reconstructed activations |

Sources: [evaluation.py](), [README.md:150-156]()

## Pretrained Dictionary Support

### Dictionary Download and Usage

The repository includes tools for downloading and using pretrained dictionaries:

- Automated dictionary downloader script (`pretrained_dictionary_downloader.sh`)
- Support for loading dictionaries through the `from_pretrained` method
- Support for converting and using dictionaries from other frameworks (e.g., `sae_lens`)

```mermaid
flowchart LR
    A["pretrained_dictionary_downloader.sh"] -->|"Downloads"| B["Pretrained Dictionaries"]
    B -->|"Load via"| C["AutoEncoder.from_pretrained()"]
    B -->|"Load via"| D["JumpReluAutoEncoder.from_pretrained()"]
    E["Neural Network\nActivations"] -->|"Input"| F["Dictionary Usage"]
    C & D -->|"Provide"| F
    F -->|"encode()"| G["Feature Extraction"]
    F -->|"decode()"| H["Activation Reconstruction"]
    F -->|"forward()"| I["Both Features and\nReconstruction"]
```

Sources: [pretrained_dictionary_downloader.sh](), [README.md:17-49](), [README.md:132-193]()

## Integration with External Tools

The system is designed to work with external tools and frameworks:

- Integration with `nnsight` for accessing, saving, and intervening on neural network activations
- Compatibility with SAE Bench for evaluating trained dictionaries
- Support for various language models through HuggingFace integration

```mermaid
flowchart TD
    A["dictionary_learning"] -->|"Uses"| B["nnsight\nPackage"]
    B -->|"Access Activations"| C["HuggingFace\nLanguage Models"]
    A -->|"Produces"| D["Trained Dictionaries"]
    D -->|"Can be evaluated with"| E["SAE Bench"]
    F["Neuronpedia"] -->|"Hosts"| E
```

Sources: [README.md:3-5]()

## Experimental Features

The repository also includes several experimental features:

- MLP stretchers: For training dictionaries that map MLP inputs to outputs
- Entropy-based regularization: Alternative to L1 loss for regularizing the dictionary's hidden state
- Ghost grads: Implementation of the technique described in the literature

Sources: [README.md:198-210]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tests/test_end_to_end.py](tests/test_end_to_end.py)

</details>



## Purpose and Scope

This document describes the overall architecture of the dictionary learning system, which enables training and evaluation of sparse autoencoders (SAEs) on neural network activations. It outlines the main components, their interactions, and the data flow during training and evaluation processes. For specific details about individual components like AutoEncoder models or Trainer classes, please refer to their respective wiki pages: [AutoEncoder Models](#2.1) and [Trainer Classes](#2.2).

## High-Level Architecture Overview

The dictionary learning system is built around four core components that work together to enable the training and evaluation of sparse autoencoders on neural network activations:

1. **AutoEncoder Models**: Different sparse autoencoder architectures
2. **Trainer Classes**: Training protocols for various autoencoder architectures
3. **ActivationBuffer**: Management of neural network activations
4. **Training & Evaluation Infrastructure**: Tools for training and assessing dictionaries

### System Component Diagram

```mermaid
graph TD
    subgraph "Core Components"
        AE["AutoEncoder Models"]
        TR["Trainer Classes"]
        AB["ActivationBuffer"]
        EV["Evaluation Tools"]
    end
    
    subgraph "External Dependencies"
        NN["nnsight Package"]
        LM["Language Models"]
    end
    
    subgraph "Utilities"
        DD["pretrained_dictionary_downloader.sh"]
        OPT["ConstrainedAdam Optimizer"]
    end
    
    NN <-->|"Extract Activations"| LM
    NN -->|"Feed to"| AB
    AB -->|"Provide Batched Activations"| TR
    TR -->|"Train"| AE
    AE -->|"Evaluate"| EV
    DD -->|"Download Pretrained"| AE
    OPT -->|"Optimize with Constraints"| TR
```

Sources: [README.md:52-127](). 

## Component Descriptions

### AutoEncoder Models

The system supports multiple sparse autoencoder architectures, each with its own implementation:

```mermaid
classDiagram
    class "AutoEncoder" {
        +encode()
        +decode()
        +forward()
        +from_pretrained()
    }
    
    class "GatedAutoEncoder" {
        +encode()
        +decode()
        +forward()
    }
    
    class "AutoEncoderTopK" {
        +encode()
        +decode()
        +forward()
    }
    
    class "JumpReluAutoEncoder" {
        +encode()
        +decode()
        +forward()
        +from_pretrained()
    }
    
    "AutoEncoder" <|-- "GatedAutoEncoder"
    "AutoEncoder" <|-- "AutoEncoderTopK"
    "AutoEncoder" <|-- "JumpReluAutoEncoder"
```

These autoencoder models are used to learn sparse representations of neural network activations. Each has its own architecture and training protocol.

Sources: [README.md:36-48](), [tests/test_end_to_end.py:16-21]()

### Trainer Classes

Trainer classes implement different training protocols for the autoencoder architectures:

```mermaid
classDiagram
    class "Trainer" {
        +train_step()
    }
    
    class "StandardTrainer" {
        +train_step()
    }
    
    class "GatedSAETrainer" {
        +train_step()
    }
    
    class "TopKSAETrainer" {
        +train_step()
    }
    
    class "BatchTopKSAETrainer" {
        +train_step()
    }
    
    class "JumpReluTrainer" {
        +train_step()
    }
    
    class "PAnnealTrainer" {
        +train_step()
    }
    
    class "GatedAnnealTrainer" {
        +train_step()
    }
    
    "Trainer" <|-- "StandardTrainer"
    "Trainer" <|-- "GatedSAETrainer"
    "Trainer" <|-- "TopKSAETrainer"
    "Trainer" <|-- "BatchTopKSAETrainer"
    "Trainer" <|-- "JumpReluTrainer"
    "StandardTrainer" <|-- "PAnnealTrainer"
    "GatedSAETrainer" <|-- "GatedAnnealTrainer"
```

Each trainer implements a specific training protocol as described in the corresponding research papers.

Sources: [README.md:58-67](), [tests/test_end_to_end.py:8-9]()

### ActivationBuffer

The `ActivationBuffer` class is a core component that manages neural network activations for training:

```mermaid
graph TB
    subgraph "ActivationBuffer"
        A["Text Data Generator"] -->|"Feed Strings"| B["nnsight.LanguageModel"]
        B -->|"Extract Activations"| C["Buffer Storage"]
        C -->|"Sample in Batches"| D["To Trainer"]
        E["Refresh when Depleted"] -->|"Half-depleted"| C
    end
```

The `ActivationBuffer` maintains a buffer of neural network activations extracted from a language model. It processes text data, extracts activations from specified submodules, and outputs them in batches for training. When the buffer is half-depleted, it automatically refreshes itself with new text data.

Sources: [README.md:68-70](), [tests/test_end_to_end.py:109-120]()

## Training Pipeline

The training pipeline is orchestrated by the `trainSAE` function, which coordinates the interaction between the `ActivationBuffer`, trainer classes, and autoencoder models:

```mermaid
sequenceDiagram
    participant DataGenerator as "Text Data Generator"
    participant LM as "nnsight.LanguageModel"
    participant AB as "ActivationBuffer"
    participant TSAE as "trainSAE"
    participant TC as "Trainer Class"
    participant AE as "AutoEncoder Model"
    
    DataGenerator->>LM: Feed text data
    LM->>AB: Extract activations
    AB->>TSAE: Provide batched activations
    TSAE->>TC: Configure and initialize
    TSAE->>AE: Initialize model
    
    loop For each training step
        TSAE->>AB: Get batch
        AB->>TSAE: Return activation batch
        TSAE->>TC: Pass batch
        TC->>AE: Update model weights
        
        opt Every resample_steps
            TC->>AE: Resample dead neurons
        end
        
        opt Every save_steps
            TSAE->>AE: Save checkpoint
        end
    end
    
    TSAE->>AE: Save final model
```

The training pipeline supports advanced features such as:
- Neuron resampling to revive dead neurons
- Learning rate warmup after initialization and resampling
- Sparsity penalty warmup for gradual introduction of sparsity constraints
- Learning rate decay for stable convergence
- Activation normalization for better hyperparameter transfer

Sources: [README.md:116-128](), [tests/test_end_to_end.py:173-179]()

## Dictionary Usage Workflow

Once trained, dictionaries can be used for feature extraction and reconstruction:

```mermaid
flowchart LR
    A["Trained Dictionary"] --> B{"Load Method"}
    B -->|"from_pretrained"| C["AutoEncoder"]
    B -->|"from_pretrained with sae_lens=True"| D["JumpReluAutoEncoder"]
    
    E["Neural Network Activations"] --> F{"Usage Mode"}
    F -->|"encode()"| G["Get Features"]
    F -->|"decode()"| H["Reconstruct Activations"]
    F -->|"forward()"| I["Get Features and Reconstructions"]
    
    C & D --> F
```

Users can load pretrained dictionaries and use them for feature extraction, activation reconstruction, or both.

Sources: [README.md:18-36]()

## Evaluation Process

The evaluation process assesses the quality of trained dictionaries using various metrics:

```mermaid
flowchart LR
    subgraph "Evaluation Metrics"
        M1["MSE Loss"]
        M2["L1 Loss"]
        M3["L0 (Sparsity)"]
        M4["% Neurons Alive"]
        M5["CE Difference"]
        M6["% CE Loss Recovered"]
    end
    
    A["Trained Dictionary"] --> B["evaluate() Function"]
    C["Test Activations"] --> B
    
    B --> M1 & M2 & M3 & M4 & M5 & M6
```

Metrics include:
- **MSE Loss**: Measures reconstruction quality
- **L1 Loss**: Measures feature sparsity
- **L0**: Average number of active features per input
- **% Neurons Alive**: Percentage of features that activate on at least one input
- **CE Difference**: Impact on cross-entropy loss for next token prediction
- **% CE Loss Recovered**: Percentage of model's performance retained when replacing activations with reconstructions

Sources: [README.md:150-193](), [tests/test_end_to_end.py:237-245]()

## File and Directory Structure

The repository follows a structured organization:

```mermaid
graph TD
    Root["dictionary_learning/"] --> Dict["dictionary.py (AutoEncoder Classes)"]
    Root --> Trainers["trainers/ (Trainer Classes)"]
    Root --> Buffer["buffer.py (ActivationBuffer)"]
    Root --> Training["training.py (trainSAE)"]
    Root --> Eval["evaluation.py (Evaluation Tools)"]
    Root --> Utils["utils.py (Utility Functions)"]
    Root --> Script["pretrained_dictionary_downloader.sh"]
    
    Trainers --> Std["standard.py (StandardTrainer)"]
    Trainers --> TopK["top_k.py (TopKSAETrainer)"]
    Trainers --> GDM["gdm.py (GatedSAETrainer)"]
    Trainers --> BatchK["batch_top_k.py (BatchTopKSAETrainer)"]
    Trainers --> JR["jumprelu.py (JumpReluTrainer)"]
    Trainers --> PA["p_anneal.py (PAnnealTrainer)"]
    Trainers --> GA["gated_anneal.py (GatedAnnealTrainer)"]
```

Sources: [README.md:58-67]()

## Component Interactions During Model Training

This diagram illustrates how the components interact during the training process in code terms:

```mermaid
graph TD
    subgraph "Configuration Phase"
        A["trainer_configs List"] -->|"Contains Dict Parameters"| B["trainSAE Function"]
    end
    
    subgraph "Data Preparation"
        C["hf_dataset_to_generator"] -->|"Creates Text Iterator"| D["ActivationBuffer Constructor"]
        E["nnsight.LanguageModel"] -->|"Provides model.submodule"| D
        D -->|"Creates"| F["ActivationBuffer Instance"]
    end
    
    subgraph "Training Phase"
        B -->|"Receives"| F
        B -->|"Initializes"| G["Trainer Instance"]
        G -->|"Initializes"| H["AutoEncoder Instance"]
        F -->|"buffer.__iter__"| I["Activation Batches"]
        I -->|"batch"| G
        G -->|"trainer.train_step"| H
        H -->|"Updated Weights"| J["Trained Dictionary"]
    end
    
    subgraph "Saving Phase"
        B -->|"Save Steps"| K["Checkpoints"]
        B -->|"Final Save"| L["ae.pt & config.json"]
    end
```

Sources: [README.md:72-121](), [tests/test_end_to_end.py:173-179]()

## Conclusion

The dictionary learning system provides a flexible and extensible framework for training and evaluating sparse autoencoders on neural network activations. Its modular architecture allows for easy implementation of different autoencoder architectures and training protocols, while the `ActivationBuffer` provides efficient management of neural network activations. The system supports advanced training features and provides comprehensive evaluation metrics to assess dictionary quality.

---

# Page: AutoEncoder Models

# AutoEncoder Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the various autoencoder model implementations provided by the dictionary learning framework. These models serve as the core components for learning sparse representations of neural network activations. The autoencoders described here are specifically designed for dictionary learning on transformer model activations and implement different architectural approaches to sparse feature extraction.

For information about how these models are trained, see [Trainer Classes](#2.2).

## Model Overview

The dictionary learning framework provides four main autoencoder architectures, each implementing a different approach to sparse feature encoding:

```mermaid
classDiagram
    class AutoEncoder {
        +encode()
        +decode()
        +forward()
        +from_pretrained()
    }
    
    class GatedAutoEncoder {
        +encode()
        +decode()
        +forward()
    }
    
    class AutoEncoderTopK {
        +encode()
        +decode()
        +forward()
    }
    
    class JumpReluAutoEncoder {
        +encode()
        +decode()
        +forward()
        +from_pretrained()
    }
    
    AutoEncoder <|-- GatedAutoEncoder
    AutoEncoder <|-- AutoEncoderTopK
    AutoEncoder <|-- JumpReluAutoEncoder
```

Sources: [README.md:55-58]()

## Common Interface

All autoencoder models share a common interface with these key methods:

| Method | Description |
|--------|-------------|
| `encode(x)` | Transforms input activations into sparse feature representations |
| `decode(h)` | Reconstructs activations from sparse feature representations |
| `forward(x, output_features=False)` | Runs both encode and decode, optionally returning features |
| `from_pretrained(path)` | Class method to load a pretrained model |

This consistent interface allows users to switch between autoencoder architectures while maintaining the same usage patterns for encoding activations, reconstructing them, or obtaining sparse features.

Sources: [README.md:18-36]()

## Base AutoEncoder

The standard `AutoEncoder` is the foundational model for sparse dictionary learning, implementing the approach described in Bricken et al., 2023.

```mermaid
graph TD
    subgraph "AutoEncoder Architecture"
        input["Input Activations"]
        encoder["Encoder (Linear)"]
        relu["ReLU + L1 Regularization"]
        decoder["Decoder (Linear)"]
        output["Reconstructed Activations"]
        
        input --> encoder
        encoder --> relu
        relu --> decoder
        decoder --> output
    end
```

### Key Characteristics

- Linear encoder + ReLU activation + Linear decoder architecture
- L1 regularization on encoded features to promote sparsity
- Decoder weights typically constrained to unit norm
- Can be loaded from pretrained weights

### Usage Example

```python
# Load from pretrained
ae = AutoEncoder.from_pretrained("path/to/dictionary/weights")

# Get features from activations
features = ae.encode(activations)

# Reconstruct activations
reconstructed = ae.decode(features)

# Get reconstruction directly
reconstructed = ae(activations)

# Get both features and reconstruction
reconstructed, features = ae(activations, output_features=True)
```

Sources: [README.md:18-36](), [README.md:55-56]()

## GatedAutoEncoder

The `GatedAutoEncoder` implements the approach described in Rajamanoharan et al., 2024, which uses a gating mechanism to control feature activation.

```mermaid
graph TD
    subgraph "GatedAutoEncoder Architecture"
        input["Input Activations"]
        encoder1["Feature Encoder (Linear)"]
        encoder2["Gate Encoder (Linear)"]
        mult["Multiply (Element-wise)"]
        decoder["Decoder (Linear)"]
        output["Reconstructed Activations"]
        
        input --> encoder1
        input --> encoder2
        encoder1 --> mult
        encoder2 --> mult
        mult --> decoder
        decoder --> output
    end
```

### Key Characteristics

- Dual encoder architecture with feature and gate paths
- Element-wise multiplication of feature and gate activations
- Improved feature disentanglement compared to standard SAE
- Trained with specific loss functions for the gating mechanism

Sources: [README.md:56](), [README.md:62]()

## AutoEncoderTopK

The `AutoEncoderTopK` implements a top-k selection approach to sparsity as described in Gao et al., 2024.

```mermaid
graph TD
    subgraph "AutoEncoderTopK Architecture"
        input["Input Activations"]
        encoder["Encoder (Linear)"]
        topk["Top-K Activation"]
        decoder["Decoder (Linear)"]
        output["Reconstructed Activations"]
        
        input --> encoder
        encoder --> topk
        topk --> decoder
        decoder --> output
    end
```

### Key Characteristics

- Uses top-k selection instead of ReLU + L1 regularization for sparsity
- Only keeps the k largest activations per input, setting others to zero
- Potentially more deterministic sparsity pattern than L1 regularization
- The k parameter can be fixed or adjusted during training

Sources: [README.md:56](), [README.md:63]()

## JumpReluAutoEncoder

The `JumpReluAutoEncoder` implements the JumpReLU activation function as described in Rajamanoharan et al., 2024.

```mermaid
graph TD
    subgraph "JumpReluAutoEncoder Architecture"
        input["Input Activations"]
        encoder["Encoder (Linear)"]
        jumprelu["JumpReLU Activation"]
        decoder["Decoder (Linear)"]
        output["Reconstructed Activations"]
        
        input --> encoder
        encoder --> jumprelu
        jumprelu --> decoder
        decoder --> output
    end
```

### Key Characteristics

- Uses JumpReLU activation function that has a discontinuity at zero
- Features a special `from_pretrained` method that supports loading from sae_lens models
- Compatible with the JumpReLU training protocol

### Loading from sae_lens

This model has special support for loading pretrained models from the sae_lens framework:

```python
ae = JumpReluAutoEncoder.from_pretrained(
    load_from_sae_lens=True,
    release="your_release_name",
    sae_id="your_sae_id"
)
```

Sources: [README.md:38-48](), [README.md:64]()

## Autoencoder Usage in Dictionary Learning Pipeline

The autoencoder models fit into the larger dictionary learning system as follows:

```mermaid
flowchart LR
    subgraph "Dictionary Learning System"
        direction LR
        
        A["Neural Network\nActivations"] --> B["ActivationBuffer"]
        B --> |"Batch Activations"| C["Trainer"]
        C --> |"Update Weights"| D["AutoEncoder Model"]
        D --> |"Encode"| E["Sparse Features"]
        D --> |"Decode"| F["Reconstructed\nActivations"]
        D --> |"Save"| G["Trained Dictionary"]
        G --> |"Load"| H["from_pretrained()"]
        H --> D
    end
```

The autoencoder models serve as the core representation learning component of the system, transforming high-dimensional neural network activations into sparse feature representations that can be more easily interpreted.

Sources: [README.md:52-58](), [README.md:17-36]()

## Implementation Details

### Neural Network Integration

The autoencoder models are designed to work with activations from transformer-based language models, accessed via the `nnsight` package. They can process activations from various components including:

- MLP outputs
- Attention outputs
- Residual stream activations
- Embedding layer outputs

### Dimensionality

Typical configurations include:

| Component | Example Input Dimension | Dictionary Size |
|-----------|-------------------------|-----------------|
| MLP output | 512 | 8,192 (16x) |
| Attention output | 512 | 8,192 (16x) |
| Residual stream | 512 | 8,192 (16x) |

The dictionary size is commonly set to a multiple of the input dimension, with 16x being a common choice to provide sufficient representational capacity.

Sources: [README.md:81-90](), [README.md:149-193]()

## Advanced Features

### Dictionary Scaling

When `normalize_activations=True` is passed during training, the autoencoder weights are automatically scaled before saving, allowing the model to be used without normalizing activations during inference. This facilitates hyperparameter transfer between different layers and models.

### Neuron Resampling

Dead neurons (dictionary features that never activate) can be periodically resampled during training to improve utilization of the dictionary capacity, as described in Bricken et al., 2023.

Sources: [README.md:122-128]()

---

# Page: Trainer Classes

# Trainer Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tests/test_end_to_end.py](tests/test_end_to_end.py)

</details>



## Purpose and Scope

Trainer Classes in the dictionary_learning repository implement different training algorithms for sparse autoencoders (SAEs). Each trainer is paired with a corresponding autoencoder architecture, implementing the specific training protocol described in its respective research paper. This page documents the available trainer classes, their relationships, configuration options, and how they're used in the training pipeline. For information about the autoencoder models themselves, see [AutoEncoder Models](#2.1).

Sources: [README.md:58-66]()

## Trainer Class Hierarchy

The following diagram illustrates the inheritance hierarchy of trainer classes in the repository:

```mermaid
classDiagram
    class Trainer {
        +train_step()
        +train(steps)
    }
    
    class StandardTrainer {
        +train_step()
        +l1_loss()
        +l2_loss()
    }
    
    class GatedSAETrainer {
        +train_step()
        +gated_loss()
    }
    
    class TopKSAETrainer {
        +train_step()
        +topk_loss()
    }
    
    class BatchTopKSAETrainer {
        +train_step()
        +batchtopk_loss()
    }
    
    class JumpReluTrainer {
        +train_step()
        +jumprelu_loss()
    }
    
    class PAnnealTrainer {
        +train_step()
        +get_l1_coefficient()
    }
    
    class GatedAnnealTrainer {
        +train_step()
        +get_l1_coefficient()
    }
    
    Trainer <|-- StandardTrainer
    Trainer <|-- GatedSAETrainer
    Trainer <|-- TopKSAETrainer
    Trainer <|-- BatchTopKSAETrainer
    Trainer <|-- JumpReluTrainer
    StandardTrainer <|-- PAnnealTrainer
    GatedSAETrainer <|-- GatedAnnealTrainer
```

Sources: [README.md:59-66](), [tests/test_end_to_end.py:8-9]()

## Trainer and Autoencoder Pairing

Each trainer is designed to work with a specific autoencoder architecture. The following diagram shows the relationships between trainers and autoencoder classes:

```mermaid
graph TD
    subgraph "Trainer Classes"
        ST["StandardTrainer"]
        GST["GatedSAETrainer"]
        TKT["TopKSAETrainer"]
        BTKT["BatchTopKSAETrainer"]
        JRT["JumpReluTrainer"]
        PAT["PAnnealTrainer"]
        GAT["GatedAnnealTrainer"]
    end

    subgraph "AutoEncoder Classes"
        AE["AutoEncoder"]
        GAE["GatedAutoEncoder"]
        AETK["AutoEncoderTopK"]
        JRAE["JumpReluAutoEncoder"]
    end

    ST --> AE
    GST --> GAE
    TKT --> AETK
    BTKT --> AETK
    JRT --> JRAE
    PAT --> AE
    GAT --> GAE
```

Sources: [README.md:56-66](), [tests/test_end_to_end.py:17-21](), [tests/test_end_to_end.py:126-143](), [tests/test_end_to_end.py:149-166]()

## Standard Trainer

The `StandardTrainer` implements the training scheme similar to that described in Bricken et al. (2023). It balances reconstruction loss with sparsity using an L1 penalty.

### Key Parameters

| Parameter | Description |
|-----------|-------------|
| `activation_dim` | Dimensionality of the input activations |
| `dict_size` | Size of the dictionary (feature count) |
| `lr` | Learning rate |
| `l1_penalty` | Coefficient for L1 sparsity penalty |
| `warmup_steps` | Number of steps for LR warmup |
| `sparsity_warmup_steps` | Steps for sparsity penalty warmup |
| `resample_steps` | Frequency of neuron resampling |
| `decay_start` | Step at which LR decay begins |

### Example Configuration

```python
standard_trainer_config = {
    "trainer": StandardTrainer,
    "dict_class": AutoEncoder,
    "activation_dim": activation_dim,
    "dict_size": expansion_factor * activation_dim,
    "lr": learning_rate,
    "l1_penalty": sparsity_penalty,
    "warmup_steps": warmup_steps,
    "sparsity_warmup_steps": None,
    "decay_start": decay_start,
    "steps": steps,
    "resample_steps": resample_steps,
    "device": device,
}
```

Sources: [README.md:60](), [tests/test_end_to_end.py:148-167]()

## Specialized Trainers

### GatedSAETrainer

Implements the training scheme for Gated SAEs as described by Rajamanoharan et al. (2024). This approach uses a gating mechanism to control feature activation.

### TopKSAETrainer

Implements the training scheme for Top-K SAEs described by Gao et al. (2024). This approach selects the top-k features for each activation.

#### Key Parameters

| Parameter | Description |
|-----------|-------------|
| `k` | Number of features to activate per input |
| `auxk_alpha` | Auxiliary loss coefficient |
| `warmup_steps` | Steps for LR warmup |
| `decay_start` | When LR decay starts |

#### Example Configuration

```python
topk_trainer_config = {
    "trainer": TopKTrainer,
    "dict_class": AutoEncoderTopK,
    "lr": None,  # Special case for TopKTrainer
    "activation_dim": activation_dim,
    "dict_size": expansion_factor * activation_dim,
    "k": k,
    "auxk_alpha": auxk_alpha,
    "warmup_steps": 0,
    "decay_start": decay_start,
    "steps": steps,
    "device": device,
}
```

### BatchTopKSAETrainer

Implements the training scheme for Batch Top-K SAEs described by Bussmann et al. (2024). Unlike the regular TopK approach, this selects features based on activation across the entire batch.

### JumpReluTrainer

Implements the training scheme for JumpReLU SAEs described by Rajamanoharan et al. (2024). This approach uses a modified ReLU activation with a "jump" threshold.

Sources: [README.md:61-64](), [tests/test_end_to_end.py:126-143]()

## Trainers with Annealing

### PAnnealTrainer

Extends the `StandardTrainer` by providing an option to anneal the sparsity parameter p over the course of training. This can help achieve better sparsity characteristics.

### GatedAnnealTrainer

Extends the `GatedSAETrainer` with p-annealing capabilities, similar to `PAnnealTrainer`.

Sources: [README.md:65-66]()

## Training Pipeline

The following diagram shows how trainers fit into the overall training pipeline:

```mermaid
flowchart TD
    AB["ActivationBuffer"] -->|Batched Activations| TS["trainSAE Function"]
    
    TC["Trainer Configs"] -->|Configure| TS
    
    TS -->|Initialize| TR["Trainer Instance"]
    TR -->|Create| AE["AutoEncoder"]
    
    TR -->|Train| AE
    
    subgraph "Training Loop"
        TR -->|Get Batch| AB
        TR -->|Forward Pass| AE
        TR -->|Calculate Loss| TR
        TR -->|Update Weights| AE
        TR -->|Resample If Needed| AE
    end
    
    AE -->|Save Dictionary| SD["Trained Dictionary"]
```

Sources: [README.md:67-121](), [tests/test_end_to_end.py:173-179]()

## Common Training Features

All trainers support several common training features:

### Neuron Resampling

If `resample_steps` is specified, dead neurons are periodically resampled according to the procedure described in Bricken et al. (2023).

### Learning Rate Management

- **Warmup**: If `warmup_steps` is specified, a linear LR warmup is applied at the start of training and after each neuron resampling.
- **Decay**: If `decay_start` is specified, a linear LR decay is applied from that step to the end of training.

### Sparsity Control

- **Sparsity Penalty Warmup**: If `sparsity_warmup_steps` is specified, a linear warmup is applied to the sparsity penalty at the start of training.

Sources: [README.md:122-128]()

## Using Trainers with trainSAE

The trainers are configured and used through the `trainSAE` function, which is the main entry point for training sparse autoencoders.

### Example Usage

```python
from dictionary_learning.training import trainSAE
from dictionary_learning.trainers.standard import StandardTrainer

# Create trainer configuration
trainer_cfg = {
    "trainer": StandardTrainer,
    "dict_class": AutoEncoder,
    "activation_dim": activation_dim,
    "dict_size": dictionary_size,
    "lr": 1e-3,
    "device": device,
}

# Train the sparse autoencoder
ae = trainSAE(
    data=buffer,  # ActivationBuffer or PyTorch DataLoader
    trainer_configs=[trainer_cfg],
    steps=10000,
    save_dir="./output",
)
```

The `trainSAE` function accepts a list of trainer configurations, allowing multiple trainers to be run in sequence or in parallel.

Sources: [README.md:72-121](), [tests/test_end_to_end.py:173-179]()

## Trainer Initialization and Training Flow

```mermaid
sequenceDiagram
    participant TS as trainSAE
    participant TC as Trainer Class
    participant TI as Trainer Instance
    participant AE as AutoEncoder
    participant OPT as ConstrainedAdam
    
    TS->>TC: Create trainer with config
    TC->>AE: Initialize autoencoder
    TC->>OPT: Initialize optimizer
    TC->>TI: Return initialized trainer
    
    TS->>TI: train(steps)
    
    loop For each step
        TI->>AE: Forward pass
        AE->>TI: Return features & reconstruction
        TI->>TI: Calculate losses
        TI->>OPT: Optimizer step
        alt If resample_steps and step % resample_steps == 0
            TI->>AE: Resample dead neurons
        end
    end
    
    TS->>AE: Return trained autoencoder
```

Sources: [README.md:122-126](), [tests/test_end_to_end.py:173-179]()

---

# Page: ActivationBuffer

# ActivationBuffer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tests/test_end_to_end.py](tests/test_end_to_end.py)

</details>



The ActivationBuffer is a core component in the dictionary learning system that manages the extraction, storage, and batching of neural network activations used to train sparse autoencoders. This document explains how the ActivationBuffer works, how to configure it, and how it integrates with other system components.

For information about training sparse autoencoders with the activations, see [Trainer Classes](#2.2). For details on different autoencoder architectures, see [AutoEncoder Models](#2.1).

## Purpose and Role

The ActivationBuffer serves as an intermediate layer between language models and autoencoder trainers, performing several critical functions:

1. Extracts activations from specific components of neural networks using nnsight
2. Maintains a buffer of these activations in memory
3. Delivers batches of activations to trainers
4. Automatically refreshes its content when depleted
5. Handles device management for efficient memory usage

This design allows for efficient training by decoupling the activation extraction process from the training loop, enabling continuous training without waiting for new activations to be generated.

Sources: [README.md:68-70]()

## Architecture and Data Flow

Below is a diagram showing how the ActivationBuffer fits into the overall system:

```mermaid
flowchart LR
    subgraph "Text Data Source"
        TG["Text Generator"]
    end
    
    subgraph "Language Model (nnsight)"
        LM["LanguageModel"]
        SM["submodule\n(e.g., MLP, Attention)"]
    end
    
    subgraph "ActivationBuffer"
        BUFF["Storage Buffer\n(n_ctxs × d_submodule)"]
        BATCH["Batch Generator"]
        REFRESH["Auto-Refresh Logic"]
    end
    
    subgraph "Training System"
        TRAIN["Trainers"]
        AE["AutoEncoder Models"]
    end
    
    TG -->|"text strings"| LM
    LM -->|"forward pass"| SM
    SM -->|"activations"| BUFF
    BUFF -->|"batched activations\n(out_batch_size)"| BATCH
    BATCH -->|"activation batches"| TRAIN
    TRAIN -->|"update weights"| AE
    
    REFRESH -.- BUFF
    REFRESH -->|"when half-depleted"| TG
```

Sources: [README.md:97-105](), [tests/test_end_to_end.py:109-120]()

## Initialization and Configuration

The ActivationBuffer is initialized with the following parameters:

```mermaid
classDiagram
    class ActivationBuffer {
        +__init__(data, model, submodule, n_ctxs, d_submodule, device, ctx_len, refresh_batch_size, out_batch_size, io)
        +__iter__()
        +__next__()
    }
```

| Parameter | Description | Default |
|-----------|-------------|---------|
| `data` | Iterator yielding text strings | Required |
| `model` | nnsight LanguageModel instance | Required |
| `submodule` | Neural network component to extract activations from | Required |
| `n_ctxs` | Number of contexts (examples) to store in buffer | Required |
| `d_submodule` | Output dimension of the submodule | Required |
| `device` | Device to store activations on (e.g., "cuda:0") | Required |
| `ctx_len` | Length of each context (sequence) | Optional |
| `refresh_batch_size` | Batch size when refreshing buffer | Optional |
| `out_batch_size` | Size of batches yielded to trainers | Optional |
| `io` | Mode of operation ("out" or "in_to_out") | "out" |

Sources: [tests/test_end_to_end.py:109-120](), [README.md:97-105]()

## Operation Mechanism

The ActivationBuffer operates through an iterative process:

1. **Initialization**: Fills the buffer with activations by processing text data through the language model
2. **Batch Delivery**: When iterated over, delivers batches of activations of size `out_batch_size`
3. **Auto-Refresh**: When approximately half of the buffer has been consumed, it starts refreshing with new data
4. **Submodule Handling**: For components that output tuples (like residual streams), it automatically extracts the first element

```mermaid
sequenceDiagram
    participant TG as Text Generator
    participant LM as Language Model
    participant AB as ActivationBuffer
    participant TR as Trainer
    
    Note over AB: Initialization Phase
    AB->>TG: Request text data
    TG->>AB: Provide text strings
    AB->>LM: Forward pass with text
    LM->>AB: Return activations
    AB->>AB: Store in buffer
    
    Note over AB: Usage Phase
    TR->>AB: Request batch
    AB->>TR: Provide activation batch
    TR->>AB: Request next batch
    AB->>TR: Provide next batch
    
    Note over AB: When buffer half depleted
    AB->>TG: Request more text data
    TG->>AB: Provide new text strings
    AB->>LM: Forward pass with new text
    LM->>AB: Return new activations
    AB->>AB: Replenish buffer
```

Sources: [README.md:68-70](), [tests/test_end_to_end.py:109-120](), [tests/test_end_to_end.py:222-235]()

## Usage in Training Pipeline

The ActivationBuffer serves as the data source for the `trainSAE` function, which trains sparse autoencoders:

```mermaid
flowchart LR
    subgraph "Data Preparation"
        DATA["Text Data"]
        GEN["Data Generator"]
        MODEL["LanguageModel"]
        SUB["Submodule"]
        ABUFF["ActivationBuffer"]
    end
    
    subgraph "Training Configuration"
        CFG["Trainer Config"]
        TRAIN["trainSAE Function"]
    end
    
    subgraph "Output"
        AE["Trained AutoEncoder"]
    end
    
    DATA -->|"Load/Generate"| GEN
    GEN -->|"Text Iterator"| ABUFF
    MODEL -->|"Model Reference"| ABUFF
    SUB -->|"Submodule Reference"| ABUFF
    
    ABUFF -->|"data=buffer"| TRAIN
    CFG -->|"trainer_configs"| TRAIN
    
    TRAIN -->|"Train & Return"| AE
```

Sources: [README.md:117-120](), [tests/test_end_to_end.py:173-179]()

## Usage Example

Here's a complete example of how to use the ActivationBuffer in a training pipeline:

1. Initialize language model and data source
2. Create the ActivationBuffer
3. Configure trainers
4. Train the autoencoder

The key section for ActivationBuffer initialization is:

```python
buffer = ActivationBuffer(
    data=data,
    model=model,
    submodule=submodule,
    d_submodule=activation_dim,  # output dimension of the model component
    n_ctxs=3e4,  # buffer capacity (adjust based on available memory)
    device=device,
)
```

You can then use this buffer as the data source for training:

```python
ae = trainSAE(
    data=buffer,
    trainer_configs=[trainer_cfg],
)
```

Sources: [README.md:83-120]()

## Advanced Features

### Handling Different Activation Types

The ActivationBuffer automatically handles different types of activations:

- **Regular Tensor Activations**: Used directly
- **Tuple Activations**: The first element is extracted (common for residual stream activations)

### MLP Stretcher Mode

For experimental purposes, the ActivationBuffer supports an "in_to_out" mode that can be used to create MLP stretchers:

```mermaid
flowchart LR
    subgraph "Standard Mode (io='out')"
        IN1["MLP Input"] --> MLP1["MLP"] --> OUT1["MLP Output"] --> BUFF1["Buffer\nStores Output"]
    end
    
    subgraph "Stretcher Mode (io='in_to_out')"
        IN2["MLP Input"] --> BUFF2["Buffer\nStores Input"]
        IN2 --> MLP2["MLP"] --> OUT2["MLP Output"]
        AE["AutoEncoder"] -->|"Trained to predict"| OUT2
    end
```

To use this mode, set the `io` parameter to `'in_to_out'` instead of the default `'out'`.

Sources: [README.md:204-207]()

## Integration with Evaluation

The ActivationBuffer is also used in the evaluation process to provide test activations:

```mermaid
flowchart LR
    subgraph "Evaluation Setup"
        DATA["Test Data"]
        BUFF["ActivationBuffer"]
        DICT["Trained Dictionary"]
        EVAL["evaluate Function"]
    end
    
    subgraph "Evaluation Metrics"
        MSE["MSE Loss"]
        L1["L1 Loss"]
        L0["L0 (Sparsity)"]
        VE["Variance Explained"]
        CE["Cross-Entropy Diff"]
    end
    
    DATA -->|"Text Data"| BUFF
    BUFF -->|"Test Activations"| EVAL
    DICT -->|"Dictionary Model"| EVAL
    
    EVAL --> MSE & L1 & L0 & VE & CE
```

Sources: [tests/test_end_to_end.py:222-245]()

## Performance Considerations

When configuring an ActivationBuffer, consider these performance factors:

- **Buffer Size (`n_ctxs`)**: Larger buffers reduce overhead of refreshing but consume more memory
- **Batch Sizes**:
  - `refresh_batch_size`: Affects efficiency of language model forward passes
  - `out_batch_size`: Affects training efficiency and memory usage
- **Device Management**: All activations are stored on the specified device, so ensure sufficient memory

Sources: [tests/test_end_to_end.py:109-120](), [README.md:97-105]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This guide explains how to use the dictionary learning system for training and utilizing sparse autoencoders (SAEs) on neural network activations. It provides step-by-step instructions for both using pretrained dictionaries and training custom ones. For installation instructions, see [Installation and Setup](#3.1); for detailed information on system architecture, see [System Architecture](#2).

## System Usage Overview

The dictionary learning system provides two primary workflows:

1. **Using pretrained dictionaries** - Load existing dictionaries to extract features from neural network activations or reconstruct activations from features.
2. **Training new dictionaries** - Configure and train custom sparse autoencoders on neural network activations.

```mermaid
flowchart LR
    A["Neural Network Activations"] --> B{"Usage Mode"}
    B -->|"1. Use Pretrained Dictionary"| C["Load with from_pretrained()"]
    B -->|"2. Train New Dictionary"| D["Configure & Train with trainSAE()"]
    C --> E["Extract Features (encode)"]
    C --> F["Reconstruct Activations (decode)"]
    D --> G["Trained Dictionary"]
    G --> E
    G --> F
```

Sources: [README.md:16-36](), [README.md:52-131]()

## Using Pretrained Dictionaries

Pretrained dictionaries can be loaded and used for feature extraction or activation reconstruction. The system provides the following interface for working with pretrained dictionaries:

```mermaid
classDiagram
    class AutoEncoder {
        +encode(activations)
        +decode(features)
        +forward(activations, output_features)
        +from_pretrained(path)
    }
    
    class JumpReluAutoEncoder {
        +encode(activations)
        +decode(features)
        +forward(activations, output_features)
        +from_pretrained(path, load_from_sae_lens, release, sae_id)
    }
    
    JumpReluAutoEncoder --|> AutoEncoder
```

Sources: [README.md:16-36]()

### Loading Dictionaries

To load a pretrained dictionary, use the `from_pretrained` method of the `AutoEncoder` class:

```python
from dictionary_learning import AutoEncoder

# Load autoencoder
ae = AutoEncoder.from_pretrained("path/to/dictionary/weights")
```

For JumpReLU SAEs from `sae_lens`, use:

```python
from dictionary_learning import JumpReluAutoEncoder

ae = JumpReluAutoEncoder.from_pretrained(
    load_from_sae_lens=True,
    release="your_release_name",
    sae_id="your_sae_id"
)
```

Sources: [README.md:16-24](), [README.md:38-48]()

### Using Dictionary Functions

Once loaded, dictionaries provide three main methods for working with activations:

1. **encode** - Extracts sparse features from neural network activations
2. **decode** - Reconstructs activations from sparse features
3. **forward** - Performs both encoding and decoding in a single step

Example usage:

```python
# Get features from activations
features = ae.encode(activations)

# Reconstruct activations from features
reconstructed_activations = ae.decode(features)

# Get reconstruction (encode & decode in one step)
reconstructed_activations = ae(activations)

# Get both features and reconstruction
reconstructed_activations, features = ae(activations, output_features=True)
```

Sources: [README.md:25-35]()

### Downloading Pretrained Dictionaries

The repository provides a script to download pretrained dictionaries:

```bash
./pretrained_dictionary_downloader.sh
```

This downloads dictionaries for various submodules of the Pythia-70m-deduped model, including MLP outputs, attention outputs, and residual streams.

Sources: [README.md:132-146]()

## Training Custom Dictionaries

Training your own dictionaries involves setting up an activation buffer, configuring a trainer, and running the training process.

```mermaid
sequenceDiagram
    participant D as "Data Source"
    participant M as "LanguageModel (nnsight)"
    participant B as "ActivationBuffer"
    participant T as "Trainer"
    participant A as "AutoEncoder"
    
    D->>M: Feed text data
    M->>B: Extract activations from submodule
    B->>T: Provide batched activations
    T->>A: Update weights (train_step)
    T->>A: Repeat until training completion
    Note over A: Trained Dictionary
```

Sources: [README.md:52-71](), [README.md:72-121]()

### Setting Up the Activation Buffer

The `ActivationBuffer` manages neural network activations for training. It requires:

1. A data source (iterator yielding text)
2. An `nnsight` `LanguageModel` object
3. A submodule from which to extract activations

```python
from nnsight import LanguageModel
from dictionary_learning import ActivationBuffer

model = LanguageModel(
    "EleutherAI/pythia-70m-deduped",
    device_map="cuda:0",
)
submodule = model.gpt_neox.layers[1].mlp  # layer 1 MLP
activation_dim = 512  # output dimension of the MLP

data = iter([...])  # Iterator yielding strings

buffer = ActivationBuffer(
    data=data,
    model=model,
    submodule=submodule,
    d_submodule=activation_dim,
    n_ctxs=3e4,  # Buffer capacity
    device="cuda:0",
)
```

Sources: [README.md:68-105]()

### Configuring Trainers

The system supports multiple trainer types for different autoencoder architectures:

```mermaid
graph TD
    subgraph "Trainer Classes"
        Tr["Trainer"] --> ST["StandardTrainer"]
        Tr --> GSAET["GatedSAETrainer"]
        Tr --> TKSAET["TopKSAETrainer"] 
        Tr --> BTKSAET["BatchTopKSAETrainer"]
        Tr --> JRT["JumpReluTrainer"]
        ST --> PAT["PAnnealTrainer"]
        GSAET --> GAT["GatedAnnealTrainer"]
    end
    
    subgraph "AutoEncoder Classes"
        AE["AutoEncoder"] --> GAE["GatedAutoEncoder"]
        AE --> AETK["AutoEncoderTopK"]
        AE --> JRAE["JumpReluAutoEncoder"]
    end
    
    ST -->|"trains"| AE
    GSAET -->|"trains"| GAE
    TKSAET -->|"trains"| AETK
    BTKSAET -->|"trains"| AETK
    JRT -->|"trains"| JRAE
    PAT -->|"trains with p-annealing"| AE
    GAT -->|"trains with p-annealing"| GAE
```

Sources: [README.md:56-67]()

To configure a trainer, create a dictionary with the trainer class, autoencoder class, and hyperparameters:

```python
trainer_cfg = {
    "trainer": StandardTrainer,
    "dict_class": AutoEncoder,
    "activation_dim": activation_dim,
    "dict_size": dictionary_size,
    "lr": 1e-3,
    "device": "cuda:0",
}
```

Sources: [README.md:107-115]()

### Running the Training Process

Use the `trainSAE` function to train your dictionary:

```python
from dictionary_learning.training import trainSAE

ae = trainSAE(
    data=buffer,  # ActivationBuffer or pytorch dataloader
    trainer_configs=[trainer_cfg],
)
```

Sources: [README.md:116-121]()

## Advanced Training Options

The system provides several advanced training options:

1. **Normalization** - Normalize activations to have unit mean squared norm
2. **Neuron Resampling** - Periodically resample dead neurons
3. **Learning Rate Scheduling** - Apply warmup, decay, etc.
4. **Sparsity Penalty Warmup** - Gradually increase the sparsity penalty

```mermaid
flowchart TD
    subgraph "Training Configuration Options"
        A["trainSAE()"] --> B["Normalization"]
        A --> C["Neuron Resampling"]
        A --> D["Learning Rate Scheduling"]
        A --> E["Sparsity Penalty Warmup"]
    end
    
    B -->|"normalize_activations=True"| F["Scale activations to unit mean squared norm"]
    C -->|"resample_steps=N"| G["Resample dead neurons every N steps"]
    D -->|"warmup_steps=N,\ndecay_start=M"| H["Linear warmup and decay"]
    E -->|"sparsity_warmup_steps=N"| I["Gradually increase sparsity penalty"]
```

Sources: [README.md:122-128]()

Here's a more comprehensive example with advanced options:

```python
ae = trainSAE(
    data=buffer,
    trainer_configs=[{
        "trainer": StandardTrainer,
        "dict_class": AutoEncoder,
        "activation_dim": activation_dim,
        "dict_size": dictionary_size,
        "lr": 1e-3,
        "device": "cuda:0",
        "resample_steps": 1000,  # Resample dead neurons every 1000 steps
        "warmup_steps": 100,     # Linear LR warmup for first 100 steps
        "decay_start": 5000,     # Start LR decay after 5000 steps
        "sparsity_warmup_steps": 500,  # Linear sparsity penalty warmup
    }],
    normalize_activations=True,  # Normalize activations
)
```

Sources: [README.md:122-128]()

## Evaluation and Analysis

Once a dictionary is trained, you can evaluate its performance using various metrics:

- **MSE loss** - Reconstruction quality (variance explained)
- **L1 loss** - Sparsity measure
- **L0** - Average number of active features per token
- **Percentage of neurons alive** - Fraction of features activated at least once
- **CE diff/recovery** - Impact on model's next token prediction

```mermaid
flowchart LR
    A["Trained Dictionary"] --> B["Evaluation Metrics"]
    B --> C["Reconstruction Quality\n(MSE loss/variance explained)"]
    B --> D["Sparsity Measures\n(L1 loss, L0)"]
    B --> E["Feature Utilization\n(% neurons alive)"]
    B --> F["Functional Performance\n(CE diff, % CE recovered)"]
```

Sources: [README.md:149-193]()

## Summary

This usage guide explained the key workflows for using the dictionary learning system:

1. Using pretrained dictionaries for feature extraction and activation reconstruction
2. Training custom dictionaries with various architectures and training protocols
3. Configuring advanced training options for improved performance
4. Evaluating dictionary quality with appropriate metrics

For more detailed examples and workflows, see [Example Workflows](#4.2).

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [pretrained_dictionary_downloader.sh](pretrained_dictionary_downloader.sh)

</details>



This page provides instructions for installing the dictionary learning framework and setting up your environment to train and evaluate sparse autoencoders (SAEs) on neural network activations. For information about training sparse autoencoders using the installed system, see [Training Sparse Autoencoders](#3.2). For using pretrained dictionaries, see [Using Pretrained Dictionaries](#3.3).

## System Requirements

The dictionary learning framework can be installed on systems with:

- Python 3.8 or higher
- PyTorch 1.13.0 or higher
- CUDA-compatible GPU (recommended for training)

## Basic Installation

The dictionary learning package can be installed directly using pip:

```bash
pip install dictionary-learning
```

For development purposes, you may want to clone the repository and install it in development mode:

```bash
git clone https://github.com/saprmarks/dictionary_learning
cd dictionary_learning
pip install -e .
```

Sources: [README.md:10-12]()

## Installation Workflow

The following diagram illustrates the installation process and how the components fit together:

```mermaid
flowchart TD
    A["1. Install Package"] --> B["2. Set Up Dependencies"]
    B --> C["3. Download Pretrained Dictionaries (Optional)"]
    C --> D["4. Verify Installation"]
    
    subgraph "Installation Methods"
        E["pip install dictionary-learning"]
        F["Clone repository and install in dev mode"]
    end
    
    A --- E
    A --- F
```

Sources: [README.md:7-14]()

## Dependencies

The primary dependency for this package is the `nnsight` library, which provides functionality for accessing, saving, and intervening on neural network activations. As of March 2024, `nnsight` is under active development and may undergo breaking changes.

If you plan to modify this repository or develop custom components, it's recommended to familiarize yourself with the `nnsight` library by reviewing their main tutorial at [nnsight.net](https://nnsight.net/notebooks/tutorials/walkthrough/).

### System Architecture - Dependency Relationships

```mermaid
graph TD
    subgraph "dictionary_learning Package"
        AE["AutoEncoder Classes"]
        TR["Trainer Classes"]
        AB["ActivationBuffer"]
    end
    
    subgraph "External Dependencies"
        NN["nnsight Package"]
        PT["PyTorch"]
        HF["HuggingFace Transformers"]
    end
    
    PT -->|"Base Framework"| AE
    PT -->|"Base Framework"| TR
    PT -->|"Base Framework"| AB
    NN -->|"Access Model Activations"| AB
    HF -->|"Load Models"| NN
```

Sources: [README.md:3-5]()

## Downloading Pretrained Dictionaries

The repository provides a convenient script to download pretrained dictionaries. These dictionaries can be used for feature extraction and reconstruction without having to train new models.

To download the pretrained dictionaries, run:

```bash
./pretrained_dictionary_downloader.sh
```

This will download approximately 2.5 GB of dictionaries for various submodules of EleutherAI's Pythia-70m-deduped model, including MLP outputs, attention outputs, and residual streams.

### Downloaded Directory Structure

After downloading, pretrained dictionaries will be organized as follows:

```
dictionaries/
└── pythia-70m-deduped/
    ├── mlp_out_layer1/
    │   └── 10_32768/
    │       ├── ae.pt              # The fully trained dictionary
    │       ├── config.json        # Training hyperparameters
    │       └── checkpoints/       # (Optional) Training checkpoints
    ├── mlp_out_layer2/
    │   └── 10_32768/
    │       └── ...
    ├── attn_out_layer1/
    │   └── 10_32768/
    │       └── ...
    └── ...
```

Sources: [README.md:132-145](), [pretrained_dictionary_downloader.sh:1-4]()

## Verifying Installation

After installing the package, you can verify it works by importing the main components and creating a simple autoencoder instance:

```python
from dictionary_learning import AutoEncoder
from dictionary_learning.trainers import StandardTrainer

# Should complete without errors if installation is successful
print("Dictionary learning package successfully installed!")
```

## Demo and Examples

For a quick demonstration of the system's capabilities, the authors have provided a separate demo repository that trains and evaluates two SAEs in approximately 30 minutes before plotting the results:

```
https://github.com/adamkarvonen/dictionary_learning_demo
```

This demo can help verify that your setup is working correctly and give you a practical introduction to using the system.

Sources: [README.md:14-14]()

## Ready-to-Use Workflow

The following diagram illustrates the typical workflow after installation:

```mermaid
flowchart LR
    A["Install Package"] --> B["Download Pretrained Dictionaries"]
    A --> C["Set Up Training Environment"]
    
    B --> D["Load Pretrained Dictionary"]
    D --> E["Extract Features from Model Activations"]
    
    C --> F["Train New Dictionary"]
    F --> G["Save Trained Dictionary"]
    G --> E
    
    subgraph "Key Classes Used"
        H["AutoEncoder.from_pretrained()"]
        I["ActivationBuffer"]
        J["trainSAE()"]
    end
    
    D --- H
    C --- I
    F --- J
```

Sources: [README.md:16-36](), [README.md:71-121]()

## Next Steps

After completing the installation and setup, you can:

1. Train your own dictionaries (see [Training Sparse Autoencoders](#3.2))
2. Use pretrained dictionaries (see [Using Pretrained Dictionaries](#3.3))
3. Evaluate trained dictionaries (see [Evaluation Metrics](#3.4))

Sources: [README.md:52-54]()

---

# Page: Training Sparse Autoencoders

# Training Sparse Autoencoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tests/test_end_to_end.py](tests/test_end_to_end.py)

</details>



This document explains how to train sparse autoencoders (SAEs) using the dictionary learning framework. For information about using pretrained dictionaries after training, see [Using Pretrained Dictionaries](#3.3). For information about evaluating trained dictionaries, see [Evaluation Metrics](#3.4).

## Overview of Training Pipeline

Training a sparse autoencoder involves extracting activations from a neural network, buffering them, and then training an autoencoder model to reconstruct these activations while maintaining sparsity. The `dictionary_learning` package provides all the necessary components for this process.

```mermaid
flowchart TD
    A["nnsight.LanguageModel"] -->|"Extract Activations"| B["ActivationBuffer"]
    C["Text Generator"] -->|"Provide Text Data"| A
    B -->|"Batch Activations"| D["trainSAE Function"]
    E["Trainer Configs"] -->|"Configure"| D
    D -->|"Initialize and Train"| F["Trainer Classes"]
    F -->|"Update Weights"| G["AutoEncoder Models"]
    F -->|"Use"| H["ConstrainedAdam Optimizer"]
    G -->|"Save"| I["Trained Dictionary (.pt file)"]
```

Sources: [README.md:52-126](). [tests/test_end_to_end.py:64-180]()

## Setting Up an Activation Buffer

The first step in training is to set up an `ActivationBuffer` to collect and manage neural network activations:

```mermaid
classDiagram
    class ActivationBuffer {
        +data: Iterator[str]
        +model: LanguageModel
        +submodule: Module
        +n_ctxs: int
        +ctx_len: int
        +refresh_batch_size: int
        +out_batch_size: int
        +io: str
        +d_submodule: int
        +device: str
        +__iter__()
        +__next__()
        +refresh()
    }

    class "nnsight.LanguageModel" {
        +model_name: str
        +device_map: str
    }

    ActivationBuffer --> "nnsight.LanguageModel": uses
```

The `ActivationBuffer` takes the following parameters:

| Parameter | Description |
|-----------|-------------|
| `data` | Iterator yielding text strings |
| `model` | An `nnsight` `LanguageModel` object |
| `submodule` | The specific model component to extract activations from |
| `n_ctxs` | Number of contexts to buffer |
| `ctx_len` | Context length for each text sample |
| `refresh_batch_size` | Batch size when refreshing the buffer |
| `out_batch_size` | Size of batches yielded by the buffer |
| `d_submodule` | Output dimension of the submodule |
| `device` | Device to store the activations on |
| `io` | Type of activations to extract ('out' by default) |

Example initialization from the test file:

```python
activation_buffer = ActivationBuffer(
    generator,  # iterator yielding strings
    model,      # nnsight language model
    submodule,  # e.g., model.gpt_neox.layers[1].mlp
    n_ctxs=num_inputs_in_buffer,
    ctx_len=context_length,
    refresh_batch_size=llm_batch_size,
    out_batch_size=sae_batch_size,
    io=io,
    d_submodule=activation_dim,
    device=DEVICE,
)
```

Sources: [README.md:68-70](). [tests/test_end_to_end.py:109-120]()

## Configuring Trainers

The framework supports various trainer classes, each implementing a different training protocol:

```mermaid
classDiagram
    class Trainer {
        +train_step()
    }
    
    class StandardTrainer {
        +train_step()
        +sparsity_penalty: L1
    }
    
    class GatedSAETrainer {
        +train_step()
        +gating_mechanism
    }
    
    class TopKSAETrainer {
        +train_step()
        +k_parameter
        +auxk_alpha
    }
    
    class BatchTopKSAETrainer {
        +train_step()
        +batch_level_k
    }
    
    class JumpReluTrainer {
        +train_step()
        +jump_parameter
    }
    
    class PAnnealTrainer {
        +train_step()
        +p_annealing
    }
    
    Trainer <|-- StandardTrainer
    Trainer <|-- GatedSAETrainer
    Trainer <|-- TopKSAETrainer
    Trainer <|-- BatchTopKSAETrainer
    Trainer <|-- JumpReluTrainer
    StandardTrainer <|-- PAnnealTrainer
    GatedSAETrainer <|-- "GatedAnnealTrainer"
```

Each trainer is configured via a dictionary with parameters specific to the training protocol:

| Trainer | Corresponding AutoEncoder | Key Parameters |
|---------|---------------------------|----------------|
| `StandardTrainer` | `AutoEncoder` | `l1_penalty`, `resample_steps` |
| `GatedSAETrainer` | `GatedAutoEncoder` | Gating parameters |
| `TopKSAETrainer` | `AutoEncoderTopK` | `k`, `auxk_alpha` |
| `BatchTopKSAETrainer` | `AutoEncoderTopK` | Batch-level k parameters |
| `JumpReluTrainer` | `JumpReluAutoEncoder` | Jump parameters |
| `PAnnealTrainer` | `AutoEncoder` | `p_annealing` parameters |
| `GatedAnnealTrainer` | `GatedAutoEncoder` | Gating and p-annealing parameters |

Common configuration parameters for all trainers:

| Parameter | Description |
|-----------|-------------|
| `trainer` | The trainer class |
| `dict_class` | The autoencoder class |
| `activation_dim` | Dimension of activations |
| `dict_size` | Size of the dictionary (typically a multiple of activation_dim) |
| `lr` | Learning rate |
| `warmup_steps` | Steps for LR warmup |
| `decay_start` | When to start LR decay |
| `steps` | Total training steps |
| `device` | Device to train on |

Sources: [README.md:58-66](). [tests/test_end_to_end.py:124-168]()

## Training Process with trainSAE

After setting up the activation buffer and trainer configurations, you can train an autoencoder using the `trainSAE` function:

```mermaid
sequenceDiagram
    participant User
    participant trainSAE
    participant Buffer as "ActivationBuffer"
    participant Trainer as "Trainer (e.g., StandardTrainer)"
    participant AE as "AutoEncoder"
    participant Optimizer as "ConstrainedAdam"
    
    User->>trainSAE: Call with buffer and configs
    trainSAE->>AE: Initialize autoencoder
    trainSAE->>Optimizer: Initialize optimizer
    trainSAE->>Trainer: Initialize trainer
    loop For each training step
        trainSAE->>Buffer: Get batch of activations
        Buffer-->>trainSAE: Return activations
        trainSAE->>Trainer: train_step(activations)
        Trainer->>AE: Forward pass
        AE-->>Trainer: Features and reconstructions
        Trainer->>Trainer: Calculate loss
        Trainer->>Optimizer: Backward pass and update
        Optimizer->>AE: Update weights with constraints
        
        alt If save_steps and current_step % save_steps == 0
            trainSAE->>AE: Save checkpoint
        end
    end
    trainSAE->>AE: Save final model
    trainSAE-->>User: Return trained autoencoder
```

The `trainSAE` function handles:
1. Initializing the autoencoder model and trainer
2. Training for the specified number of steps
3. Saving checkpoints if requested
4. Returning the trained autoencoder

Example usage:

```python
ae = trainSAE(
    data=activation_buffer,
    trainer_configs=trainer_configs,
    steps=steps,
    save_steps=save_steps,
    save_dir=output_dir,
    normalize_activations=True  # Optional
)
```

Sources: [README.md:116-120](). [tests/test_end_to_end.py:173-179]()

## Supported Autoencoder Architectures

The framework supports multiple autoencoder architectures:

```mermaid
classDiagram
    class AutoEncoder {
        +encode()
        +decode()
        +forward()
        +from_pretrained()
    }
    
    class GatedAutoEncoder {
        +encode(): Uses gating mechanism
        +decode()
        +forward()
    }
    
    class AutoEncoderTopK {
        +encode(): Uses top-k sparsity
        +decode()
        +forward()
    }
    
    class JumpReluAutoEncoder {
        +encode(): Uses JumpReLU activation
        +decode()
        +forward()
        +from_pretrained()
    }
    
    AutoEncoder <|-- GatedAutoEncoder
    AutoEncoder <|-- AutoEncoderTopK
    AutoEncoder <|-- JumpReluAutoEncoder
```

Each architecture is paired with a corresponding trainer that implements the appropriate training protocol.

Sources: [README.md:56-57](). [tests/test_end_to_end.py:15-21]()

## Advanced Training Options

The framework supports several advanced training techniques:

1. **Neuron Resampling**: Periodically resamples dead neurons (controlled via `resample_steps`)
2. **Learning Rate Warmup**: Linear learning rate warmup at the start of training and after resampling (controlled via `warmup_steps`)
3. **Sparsity Penalty Warmup**: Linear warmup of the sparsity penalty (controlled via `sparsity_warmup_steps`)
4. **Learning Rate Decay**: Linear learning rate decay from a specified point (controlled via `decay_start`)
5. **Activation Normalization**: Normalizes activations to have unit mean squared norm (controlled via `normalize_activations`)

Sources: [README.md:122-128]()

## Complete Training Example

Here's a complete example of training a standard autoencoder:

```python
from nnsight import LanguageModel
from dictionary_learning import ActivationBuffer, AutoEncoder
from dictionary_learning.trainers import StandardTrainer
from dictionary_learning.training import trainSAE

# Initialize language model
device = "cuda:0"
model_name = "EleutherAI/pythia-70m-deduped"
model = LanguageModel(model_name, device_map=device)
submodule = model.gpt_neox.layers[1].mlp
activation_dim = 512  # Output dimension of the MLP
dictionary_size = 16 * activation_dim

# Create data generator and activation buffer
data = iter(["This is example data", "You would need more in practice"])
buffer = ActivationBuffer(
    data=data,
    model=model,
    submodule=submodule,
    d_submodule=activation_dim,
    n_ctxs=3e4,
    device=device,
)

# Configure trainer
trainer_cfg = {
    "trainer": StandardTrainer,
    "dict_class": AutoEncoder,
    "activation_dim": activation_dim,
    "dict_size": dictionary_size,
    "lr": 1e-3,
    "l1_penalty": 2.0,
    "warmup_steps": 1000,
    "resample_steps": 5000,
    "device": device,
}

# Train the sparse autoencoder
ae = trainSAE(
    data=buffer,
    trainer_configs=[trainer_cfg],
    steps=50000,
    save_steps=5000,
    save_dir="./trained_dictionary",
    normalize_activations=True
)
```

Sources: [README.md:72-121](). [tests/test_end_to_end.py:64-180]()

## Training with Multiple Configurations

The `trainSAE` function can train multiple autoencoders in parallel by providing a list of trainer configurations:

```python
trainer_configs = [
    {
        "trainer": StandardTrainer,
        "dict_class": AutoEncoder,
        # Standard SAE parameters
    },
    {
        "trainer": TopKSAETrainer,
        "dict_class": AutoEncoderTopK,
        # TopK SAE parameters
    },
    # Add more configurations as needed
]

# Train multiple autoencoders
aes = trainSAE(
    data=buffer,
    trainer_configs=trainer_configs,
    # Other parameters
)
```

This approach allows you to compare different architectures and hyperparameters in a single training run.

Sources: [tests/test_end_to_end.py:124-168]()

## Output and Saving

After training, the SAE is saved to disk with:
1. `ae.pt`: The state dictionary of the trained autoencoder
2. `config.json`: The configuration parameters used for training
3. Optionally, checkpoints at specified intervals during training

The saved dictionary can be loaded later using the `from_pretrained` method:

```python
from dictionary_learning import AutoEncoder
ae = AutoEncoder.from_pretrained("path/to/trained_dictionary/ae.pt")
```

Sources: [README.md:19-36](). [README.md:141-146]()

---

# Page: Using Pretrained Dictionaries

# Using Pretrained Dictionaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [pretrained_dictionary_downloader.sh](pretrained_dictionary_downloader.sh)

</details>



This document explains how to download and use pretrained sparse autoencoder dictionaries for feature extraction and reconstruction from neural network activations. Pretrained dictionaries allow you to analyze and interpret neural network behavior without training your own sparse autoencoders. For information about training your own dictionaries, see [Training Sparse Autoencoders](#3.2).

## Downloading Pretrained Dictionaries

The repository provides a simple shell script for automatically downloading pretrained dictionaries from the Hugging Face repository.

```bash
./pretrained_dictionary_downloader.sh
```

This script downloads dictionaries trained on Pythia-70m-deduped model components (~2.5 GB) and extracts them to a `dictionaries` directory in your project folder.

Additional dictionaries can be found and manually downloaded from the BaU Lab's server: https://baulab.us/u/smarks/autoencoders/

Sources: [README.md:133-146](), [pretrained_dictionary_downloader.sh:1-4]()

## Directory Structure

The downloaded dictionaries follow a specific directory structure that organizes them by model, layer, component, and training parameters.

**Directory Structure for Pretrained Dictionaries**

```mermaid
flowchart TD
    A["dictionaries/"]
    B["pythia-70m-deduped/"]
    C1["mlp_out_layer1/"]
    C2["attn_out_layer2/"]
    C3["resid_post_layer3/"]
    D["10_32768/"]
    E1["ae.pt"]
    E2["config.json"]
    E3["checkpoints/"]
    F["ae_step.pt"]
    
    A --> B
    B --> C1
    B --> C2
    B --> C3
    C1 --> D
    D --> E1
    D --> E2
    D --> E3
    E3 --> F
```

For example, after using the downloader script, you'll have a path like `dictionaries/pythia-70m-deduped/mlp_out_layer1/10_32768/` containing:

- `ae.pt`: The PyTorch `state_dict` for the fully trained dictionary
- `config.json`: A JSON file with the hyperparameters used to train the dictionary
- `checkpoints/`: Optional directory containing training checkpoints of the form `ae_step.pt`

Sources: [README.md:141-144]()

## Loading and Using Pretrained Dictionaries

You can load pretrained dictionaries using the `from_pretrained` method of the `AutoEncoder` class. This method takes a path to the dictionary weights file.

**Loading and Usage Flow**

```mermaid
sequenceDiagram
    participant User as "Your Code"
    participant AE as "AutoEncoder"
    participant Dict as "Dictionary Weights"
    participant NN as "Neural Network"
    
    User->>Dict: Load pretrained dictionary
    User->>AE: AutoEncoder.from_pretrained(path)
    Dict-->>AE: Load weights
    User->>NN: Extract activations
    NN-->>User: Return activations
    User->>AE: ae.encode(activations)
    AE-->>User: Return features
    User->>AE: ae.decode(features)
    AE-->>User: Return reconstructed activations
    User->>AE: ae(activations)
    AE-->>User: Return reconstructed activations
    User->>AE: ae(activations, output_features=True)
    AE-->>User: Return reconstructed activations and features
```

### Basic Usage Example

```python
from dictionary_learning import AutoEncoder
import torch

# Load pretrained autoencoder
ae = AutoEncoder.from_pretrained("dictionaries/pythia-70m-deduped/mlp_out_layer1/10_32768/ae.pt")

# Get neural network activations using your preferred method
# This is a placeholder - replace with actual activations from your model
activations = torch.randn(64, 512)  # Batch of 64 activations, each 512-dimensional

# Extract features from activations
features = ae.encode(activations)

# Reconstruct activations from features
reconstructed_activations = ae.decode(features)

# Or use the forward method to get reconstructions directly
reconstructed_activations = ae(activations)

# Get both features and reconstructions at once
reconstructed_activations, features = ae(activations, output_features=True)
```

Sources: [README.md:18-35]()

## Dictionary Methods and Operations

All pretrained dictionaries provide three key methods for working with neural network activations:

**Dictionary Methods**

```mermaid
classDiagram
    class AutoEncoder {
        +encode(activations): features
        +decode(features): reconstructed_activations
        +forward(activations, output_features): reconstructions, features?
        +from_pretrained(path): AutoEncoder
    }
    
    class GatedAutoEncoder {
        +encode(activations): features
        +decode(features): reconstructed_activations
        +forward(activations, output_features): reconstructions, features?
    }
    
    class AutoEncoderTopK {
        +encode(activations): features
        +decode(features): reconstructed_activations
        +forward(activations, output_features): reconstructions, features?
    }
    
    class JumpReluAutoEncoder {
        +encode(activations): features
        +decode(features): reconstructed_activations
        +forward(activations, output_features): reconstructions, features?
        +from_pretrained(path, load_from_sae_lens, release, sae_id): JumpReluAutoEncoder
    }
    
    AutoEncoder <|-- GatedAutoEncoder
    AutoEncoder <|-- AutoEncoderTopK
    AutoEncoder <|-- JumpReluAutoEncoder
```

- **encode(activations)**: Converts neural network activations to sparse features
- **decode(features)**: Reconstructs activations from sparse features
- **forward(activations, output_features=False)**: Reconstructs activations and optionally returns features

Sources: [README.md:36]()

## Loading JumpReLU SAEs from sae_lens

For JumpReLU SAEs, the repository provides compatibility with the `sae_lens` format. This allows you to load models trained with the `sae_lens` library.

```python
from dictionary_learning import JumpReluAutoEncoder

# Load a JumpReLU SAE from sae_lens
ae = JumpReluAutoEncoder.from_pretrained(
    load_from_sae_lens=True,
    release="your_release_name",
    sae_id="your_sae_id"
)
```

The arguments should match those used in the `SAE.from_pretrained` call from `sae_lens`. Note that `sae_lens` must be installed in your environment for this to work.

Sources: [README.md:38-49]()

## Available Pretrained Dictionaries

The repository provides dictionaries trained on various components of the Pythia-70m-deduped model. These dictionaries are organized by model component type:

**Dictionary Types and Component Coverage**

```mermaid
flowchart TD
    A["Pythia-70m-deduped\nDictionaries"]
    B["MLP Output\nDictionaries"]
    C["Attention Output\nDictionaries"]
    D["Residual Stream\nDictionaries"]
    
    A --> B
    A --> C
    A --> D
    
    B --> B1["Layer 0 MLP"]
    B --> B2["Layer 1 MLP"]
    B --> B3["Layer 2 MLP"]
    B --> B4["Layer 3 MLP"]
    B --> B5["Layer 4 MLP"]
    B --> B6["Layer 5 MLP"]
    
    C --> C1["Layer 0 Attention"]
    C --> C2["Layer 1 Attention"]
    C --> C3["Layer 2 Attention"]
    C --> C4["Layer 3 Attention"]
    C --> C5["Layer 4 Attention"]
    C --> C6["Layer 5 Attention"]
    
    D --> D0["Embeddings"]
    D --> D1["Post Layer 0"]
    D --> D2["Post Layer 1"]
    D --> D3["Post Layer 2"]
    D --> D4["Post Layer 3"]
    D --> D5["Post Layer 4"]
    D --> D6["Post Layer 5"]
```

Sources: [README.md:144-146](), [README.md:158-193]()

## Dictionary Statistics and Performance

The repository provides statistics for the pretrained dictionaries, measured using the evaluation code. These metrics help you understand the quality and characteristics of each dictionary.

### MLP Output Dictionaries

| Layer | Variance Explained (%) | L1 | L0  | % Alive | CE Diff | % CE Recovered |
|-------|------------------------|----|-----|---------|---------|----------------|
| 0     | 97                     | 5  | 5   | 40      | 0.10    | 99             |
| 1     | 85                     | 8  | 69  | 44      | 0.06    | 95             |
| 2     | 99                     | 12 | 88  | 31      | 0.11    | 88             |
| 3     | 88                     | 20 | 160 | 25      | 0.12    | 94             |
| 4     | 92                     | 20 | 100 | 29      | 0.14    | 90             |
| 5     | 96                     | 31 | 102 | 35      | 0.15    | 97             |

### Attention Output Dictionaries

| Layer | Variance Explained (%) | L1 | L0  | % Alive | CE Diff | % CE Recovered |
|-------|------------------------|----|-----|---------|---------|----------------|
| 0     | 92                     | 8  | 128 | 17      | 0.02    | 99             |
| 1     | 87                     | 9  | 127 | 17      | 0.03    | 94             |
| 2     | 90                     | 19 | 215 | 12      | 0.05    | 93             |
| 3     | 89                     | 12 | 169 | 13      | 0.03    | 93             |
| 4     | 83                     | 8  | 132 | 14      | 0.01    | 95             |
| 5     | 89                     | 11 | 144 | 20      | 0.02    | 93             |

### Residual Stream Dictionaries

| Layer   | Variance Explained (%) | L1 | L0  | % Alive | CE Diff | % CE Recovered |
|---------|------------------------|----|-----|---------|---------|----------------|
| embed   | 96                     | 1  | 3   | 36      | 0.17    | 98             |
| 0       | 92                     | 11 | 59  | 41      | 0.24    | 97             |
| 1       | 85                     | 13 | 54  | 38      | 0.45    | 95             |
| 2       | 96                     | 24 | 108 | 27      | 0.55    | 94             |
| 3       | 96                     | 23 | 68  | 22      | 0.58    | 95             |
| 4       | 88                     | 23 | 61  | 27      | 0.48    | 95             |
| 5       | 90                     | 35 | 72  | 45      | 0.55    | 92             |

These metrics are defined as follows:

- **MSE loss/Variance Explained**: Average squared L2 distance between an activation and the autoencoder's reconstruction (shown as percentage explained)
- **L1 loss**: A measure of the autoencoder's sparsity
- **L0**: Average number of features active above a random token
- **Percentage of neurons alive**: Fraction of the dictionary features active on at least one token out of 8192 random tokens
- **CE diff**: Difference between the usual cross-entropy loss of the model for next token prediction and the cross entropy when replacing activations with the dictionary's reconstruction
- **Percentage of CE loss recovered**: When replacing the activation with the dictionary's reconstruction, the percentage of the model's cross-entropy loss on next token prediction that is recovered (relative to zero-ablating the activation)

Sources: [README.md:150-193]()

## Integration with SAE Bench

SAEs trained with the `dictionary_learning` repository can be evaluated with SAE Bench using a convenient evaluation script. This provides a standardized way to compare dictionary performance.

```
https://www.neuronpedia.org/sae-bench/info
https://github.com/adamkarvonen/SAEBench/tree/main/sae_bench/custom_saes
```

Sources: [README.md:5]()

---

# Page: Evaluation Metrics

# Evaluation Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tests/test_end_to_end.py](tests/test_end_to_end.py)

</details>



This page documents the metrics used to evaluate the performance of sparse autoencoders (SAEs) in the dictionary learning framework. Understanding these metrics is essential for comparing different dictionary architectures, assessing training quality, and diagnosing issues during development. For information about training SAEs, see [Training Sparse Autoencoders](#3.2).

## Evaluation Process

The dictionary learning framework provides a comprehensive evaluation system implemented in the `evaluation.py` module. This system calculates metrics across four key dimensions:

1. **Reconstruction Quality** - How accurately the SAE reconstructs original activations
2. **Sparsity** - How sparse the SAE's feature representations are
3. **Feature Utilization** - How efficiently the SAE's dictionary features are used
4. **Model Performance Impact** - How SAE reconstructions affect model behavior

### Evaluation Workflow

```mermaid
flowchart TD
    A["Language Model"] -->|"Extract Activations"| B["Activation Buffer"]
    B -->|"Original Activations (x)"| C["Dictionary (SAE)"]
    C -->|"Reconstructed Activations (x̂)"| D["Metric Calculation"]
    C -->|"Feature Activations (h)"| D
    B -->|"Original Activations (x)"| D
    A -->|"Logits with Original Activations"| E["Cross-Entropy Evaluation"]
    A -->|"Logits with Reconstructed Activations"| E
    A -->|"Logits with Zero-Ablated Activations"| E
    E -->|"Performance Metrics"| D
    D --> F["Evaluation Report"]
```

Sources: [tests/test_end_to_end.py:237-245]()

## Reconstruction Quality Metrics

These metrics measure how faithfully the autoencoder reconstructs the original neural network activations.

### Mean Squared Error (MSE) Loss

MSE loss (reported as `l2_loss` in the evaluation results) measures the average squared L2 distance between original activations and their reconstructions:

```
MSE = (1/n) * Σ||x - x̂||²
```

Lower values indicate better reconstruction quality.

### Fraction of Variance Explained

This metric (reported as `frac_variance_explained`) indicates what percentage of the variance in the original activations is captured by the reconstructions:

```
Variance Explained = 1 - (MSE / Var(x))
```

Values closer to 100% indicate better reconstruction quality.

### Cosine Similarity

Cosine similarity (reported as `cossim`) measures the alignment between original and reconstructed activations:

```
Cosine Similarity = (x · x̂) / (||x|| * ||x̂||)
```

Values closer to 1 indicate better alignment.

### L2 Ratio and Reconstruction Bias

These metrics assess the magnitude relationship and bias between original and reconstructed activations:

- `l2_ratio`: Ratio of L2 norms of reconstructed to original activations
- `relative_reconstruction_bias`: Measure of systematic bias in reconstructions

Sources: [tests/test_end_to_end.py:24-38](), [README.md:150-151]()

## Sparsity Metrics

These metrics assess how sparse the autoencoder's feature activations are, which is a critical property for interpretable dictionary learning.

### L1 Loss

L1 loss (reported as `l1_loss`) is calculated as the sum of the absolute values of the autoencoder's feature activations:

```
L1 Loss = Σ|h|
```

This is directly related to the L1 sparsity penalty used during training.

### L0

L0 measures the average number of features active (non-zero) per input sample. Unlike L1 which measures the magnitude of activations, L0 counts how many features are used on average to represent an input.

```mermaid
flowchart LR
    A["Input Activation x"] --> B["Encoder"]
    B --> C["Feature Vector h"]
    C --> D["Decoder"]
    D --> E["Reconstructed Activation x̂"]
    
    subgraph "Sparsity Metrics"
        F["L1 = Σ|h|"]
        G["L0 = Count(h != 0)"]
    end
    
    C --> F
    C --> G
```

Sources: [README.md:152-153]()

## Feature Utilization Metrics

### Percentage of Neurons Alive

This metric (reported as `frac_alive`) represents the fraction of dictionary features that are active on at least one token in a test set:

```
Percentage Alive = (Number of features that activate at least once) / (Total number of features) * 100%
```

A value close to 100% indicates that all features are being utilized, while a lower value suggests some features are "dead" (never activate).

Sources: [README.md:154]()

## Model Performance Impact Metrics

These metrics assess how the autoencoder affects language model performance when its activations are replaced with reconstructions.

### Cross-Entropy Metrics

The evaluation system calculates three cross-entropy loss values:

- `loss_original`: The cross-entropy loss of the model with original activations
- `loss_reconstructed`: The loss with activations replaced by SAE reconstructions
- `loss_zero`: The loss with activations zero-ablated (set to zero)

### CE Difference and Recovery Rate

- **CE Difference** (`CE diff`): The difference between the original and reconstructed cross-entropy losses. Lower values indicate minimal impact on model performance.
- **Percentage of CE Loss Recovered** (`frac_recovered`): How much of the model's performance is preserved when using reconstructed activations compared to zero-ablation:

```
Recovery Rate = (loss_zero - loss_reconstructed) / (loss_zero - loss_original) * 100%
```

Higher values (closer to 100%) indicate that the SAE's reconstructions better preserve the model's original functionality.

```mermaid
flowchart TD
    subgraph "Cross-Entropy Evaluation Process"
        A["Language Model"] --> B["Original Activations"]
        A --> C["Reconstructed Activations"]
        A --> D["Zero-Ablated Activations"]
        
        B --> E["CE Loss Original"]
        C --> F["CE Loss Reconstructed"]
        D --> G["CE Loss Zero-Ablated"]
        
        E --> H["CE Diff = Loss Original - Loss Reconstructed"]
        E --> I["Recovery Rate = (Loss Zero - Loss Reconstructed) / (Loss Zero - Loss Original)"]
        F --> I
        G --> I
    end
```

Sources: [README.md:155-156](), [tests/test_end_to_end.py:33-36]()

## Summary of Metrics

| Metric | Description | Interpretation |
|--------|-------------|----------------|
| MSE Loss / L2 Loss | Average squared error between original and reconstructed activations | Lower is better |
| Fraction Variance Explained | Percentage of variance captured by reconstructions | Higher is better (closer to 100%) |
| Cosine Similarity | Alignment between original and reconstructed activations | Higher is better (closer to 1) |
| L1 Loss | Sum of absolute values of feature activations | Depends on sparsity target |
| L0 | Average number of active features per sample | Lower indicates higher sparsity |
| Percentage of Neurons Alive | Fraction of features that activate at least once | Higher is better (closer to 100%) |
| CE Difference | Difference in cross-entropy between original and reconstructed | Lower indicates less performance impact |
| Recovery Rate | Percentage of performance recovered compared to zero-ablation | Higher is better (closer to 100%) |

Sources: [README.md:150-156](), [tests/test_end_to_end.py:24-38]()

## Example Evaluation Results

The README provides example evaluation results for dictionaries trained on different submodules of the Pythia-70m-deduped model. Below is an excerpt for MLP output dictionaries:

| Layer | Variance Explained (%) | L1 | L0 | % Alive | CE Diff | % CE Recovered |
|-------|------------------------|----|----|---------|---------|----------------|
| 0     | 97                     | 5  | 5  | 40      | 0.10    | 99             |
| 1     | 85                     | 8  | 69 | 44      | 0.06    | 95             |
| 2     | 99                     | 12 | 88 | 31      | 0.11    | 88             |
| 3     | 88                     | 20 | 160| 25      | 0.12    | 94             |
| 4     | 92                     | 20 | 100| 29      | 0.14    | 90             |
| 5     | 96                     | 31 | 102| 35      | 0.15    | 97             |

Sources: [README.md:170-180]()

## Using the Evaluation System

The evaluation function can be used as follows:

```python
from dictionary_learning.evaluation import evaluate

eval_results = evaluate(
    dictionary,           # The trained SAE
    activation_buffer,    # Buffer of activations to evaluate on
    context_length,       # Context length used for LM
    llm_batch_size,       # Batch size for LM inference
    io="out",             # Input/output mode
    device="cuda:0",      # Device to use
    n_batches=10          # Number of batches to evaluate
)
```

The function returns a dictionary containing all the evaluation metrics described above.

Sources: [tests/test_end_to_end.py:237-245]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [pretrained_dictionary_downloader.sh](pretrained_dictionary_downloader.sh)
- [tests/test_end_to_end.py](tests/test_end_to_end.py)

</details>



## Purpose and Scope
This document provides guidance for developers who want to contribute to or extend the dictionary learning system. It covers development environment setup, project structure, extension points, the testing framework, and example workflows. It is intended for technical users familiar with Python, PyTorch, and neural network concepts.

For information about using the system as an end user, please see [Usage Guide](#3).

Sources: [.gitignore]()

## Development Environment Setup

To set up a development environment for the dictionary learning project:

1. Clone the repository:
```bash
git clone https://github.com/saprmarks/dictionary_learning.git
cd dictionary_learning
```

2. Install the package in development mode:
```bash
pip install -e .
```

3. Install additional development dependencies:
```bash
pip install pytest
pip install wandb  # For experiment tracking
```

4. (Optional) Download pre-trained dictionaries for testing:
```bash
./pretrained_dictionary_downloader.sh
```

Sources: [pretrained_dictionary_downloader.sh](), [.gitignore:161-166]()

## Project Structure

The codebase follows a modular structure organized around core components:

Project Architecture
```mermaid
graph TD
    DL["dictionary_learning/"] --> D["dictionary.py (AutoEncoder models)"]
    DL --> TR["trainers/ (Training algorithms)"]
    DL --> BF["buffer.py (ActivationBuffer)"]
    DL --> TN["training.py (trainSAE function)"]
    DL --> EV["evaluation.py (Metrics)"]
    DL --> UT["utils.py (Utilities)"]
    DL --> OPT["optimizer.py (ConstrainedAdam)"]
    
    TR --> ST["standard.py (StandardTrainer)"]
    TR --> TK["top_k.py (TopKTrainer)"]
    TR --> GD["gated.py (GatedSAETrainer)"]
    TR --> JR["jump_relu.py (JumpReluTrainer)"]
    TR --> AN["anneal.py (PAnnealTrainer)"]
    
    TS["tests/"] --> TE["test_end_to_end.py"]
```

Sources: [tests/test_end_to_end.py:7-22]()

## Extending the System

### Adding New AutoEncoder Architectures

To add a new autoencoder architecture:

1. Extend one of the base AutoEncoder classes in `dictionary.py`
2. Implement the required methods: `encode()`, `decode()`, and `forward()`
3. (Optional) Implement a `from_pretrained()` class method if custom loading logic is needed

AutoEncoder Class Hierarchy
```mermaid
classDiagram
    class "AutoEncoder" {
        +encode()
        +decode()
        +forward()
        +from_pretrained()
    }
    
    class "GatedAutoEncoder" {
        +encode()
        +decode()
        +forward()
    }
    
    class "AutoEncoderTopK" {
        +encode()
        +decode()
        +forward()
    }
    
    class "JumpReluAutoEncoder" {
        +encode()
        +decode()
        +forward()
        +from_pretrained()
    }
    
    class "CustomAutoEncoder" {
        +encode()
        +decode()
        +forward()
    }
    
    "AutoEncoder" <|-- "GatedAutoEncoder"
    "AutoEncoder" <|-- "AutoEncoderTopK"
    "AutoEncoder" <|-- "JumpReluAutoEncoder"
    "AutoEncoder" <|-- "CustomAutoEncoder"
```

Sources: [tests/test_end_to_end.py:16-21]()

### Creating Custom Trainers

To create a new training algorithm:

1. Extend the base `Trainer` class or an existing trainer in the `trainers/` directory
2. Implement the `train_step()` method, which defines one step of the training process
3. Configure your trainer via the `trainer_configs` parameter in the `trainSAE()` function

Trainer Class Hierarchy
```mermaid
classDiagram
    class "Trainer" {
        +train_step()
    }
    
    class "StandardTrainer" {
        +train_step()
    }
    
    class "GatedSAETrainer" {
        +train_step()
    }
    
    class "TopKTrainer" {
        +train_step()
    }
    
    class "JumpReluTrainer" {
        +train_step()
    }
    
    class "PAnnealTrainer" {
        +train_step()
    }
    
    class "CustomTrainer" {
        +train_step()
    }
    
    "Trainer" <|-- "StandardTrainer"
    "Trainer" <|-- "GatedSAETrainer"
    "Trainer" <|-- "TopKTrainer"
    "Trainer" <|-- "JumpReluTrainer"
    "StandardTrainer" <|-- "PAnnealTrainer"
    "Trainer" <|-- "CustomTrainer"
```

Example configuration from the end-to-end test:

```python
trainer_configs = [
    {
        "trainer": TopKTrainer,
        "dict_class": AutoEncoderTopK,
        "activation_dim": activation_dim,
        "dict_size": expansion_factor * activation_dim,
        "k": k,
        "auxk_alpha": auxk_alpha,
        "warmup_steps": 0,
        "decay_start": decay_start,
        "steps": steps,
        "seed": RANDOM_SEED,
        "wandb_name": f"TopKTrainer-{MODEL_NAME}-{submodule_name}",
        "device": DEVICE,
        "layer": LAYER,
        "lm_name": MODEL_NAME,
        "submodule_name": submodule_name,
    }
]
```

Sources: [tests/test_end_to_end.py:8-9](), [tests/test_end_to_end.py:124-143]()

### Working with the ActivationBuffer

The `ActivationBuffer` class manages neural network activations for training. If you need to modify how activations are collected or processed:

1. Modify the `ActivationBuffer` class in `buffer.py`
2. Ensure compatibility with existing trainers and evaluation functions

Example ActivationBuffer configuration from the test:

```python
activation_buffer = ActivationBuffer(
    generator,
    model,
    submodule,
    n_ctxs=num_inputs_in_buffer,
    ctx_len=context_length,
    refresh_batch_size=llm_batch_size,
    out_batch_size=sae_batch_size,
    io=io,
    d_submodule=activation_dim,
    device=DEVICE,
)
```

Sources: [tests/test_end_to_end.py:15](), [tests/test_end_to_end.py:109-120]()

## Testing Framework

### End-to-End Tests

The project uses end-to-end tests to verify system correctness. The primary test file is `tests/test_end_to_end.py` which contains two main test functions:

1. `test_sae_training()`: Tests the autoencoder training process
2. `test_evaluation()`: Tests the evaluation of trained models against expected metrics

End-to-End Testing Flow
```mermaid
flowchart TD
    subgraph "test_sae_training()"
        A["Initialize model & seeds"] --> B["Setup ActivationBuffer"]
        B --> C["Configure trainers"]
        C --> D["Run trainSAE()"]
        D --> E["Verify dictionaries saved"]
    end
    
    subgraph "test_evaluation()"
        F["Initialize model & seeds"] --> G["Load dictionaries"]
        G --> H["Setup ActivationBuffer"]
        H --> I["Run evaluate()"]
        I --> J["Compare with EXPECTED_RESULTS"]
        J --> K["Assert within tolerance"]
    end
```

The tests ensure that:
- The training process runs successfully
- Dictionaries are saved correctly
- Evaluation metrics match expected values within tolerances
- Changes to the codebase don't break existing functionality

Sources: [tests/test_end_to_end.py:65-191](), [tests/test_end_to_end.py:192-260]()

### Test Configuration and Expected Results

The tests use these configurations:
- A small language model (`EleutherAI/pythia-70m-deduped`)
- Neural network layer 3 for activation extraction
- Specific random seeds (42) for reproducibility
- Expected evaluation metrics defined in `EXPECTED_RESULTS`

The expected results for each AutoEncoder type:

```python
EXPECTED_RESULTS = {
    "AutoEncoderTopK": {
        "l2_loss": 4.362327718734742,
        "l1_loss": 50.94957427978515,
        "l0": 40.0,
        "frac_variance_explained": 0.9578053653240204,
        # ... other metrics
    },
    "AutoEncoder": {
        "l2_loss": 6.822444677352905,
        "l1_loss": 19.382131576538086,
        "l0": 37.45087890625,
        # ... other metrics
    },
}
```

Sources: [tests/test_end_to_end.py:24-52](), [tests/test_end_to_end.py:55-62]()

### Adding New Tests

To add tests for new components:

1. Add test functions to `tests/test_end_to_end.py` or create new test files
2. For new architectures or trainers, add expected results to the `EXPECTED_RESULTS` dictionary
3. Use consistent random seeds for reproducibility
4. Run tests with:

```bash
# Run all tests
pytest

# Run a specific test
pytest tests/test_end_to_end.py::test_sae_training
```

When adding a new autoencoder architecture, you'll need to update the expected results:

```python
EXPECTED_RESULTS["NewArchitecture"] = {
    "l2_loss": expected_value,
    "l1_loss": expected_value,
    "l0": expected_value,
    # ... other metrics
}
```

Sources: [tests/test_end_to_end.py:24-52](), [tests/test_end_to_end.py:254-260]()

## Example Development Workflows

### Adding a New AutoEncoder Architecture

Development Flow for New Architectures
```mermaid
sequenceDiagram
    participant "Developer" as Dev
    participant "AutoEncoder" as AE
    participant "Trainer" as T
    participant "Tests" as Test
    
    Dev->>AE: Create new AutoEncoder subclass
    Dev->>T: Create/modify compatible trainer
    Dev->>Test: Add expected results to EXPECTED_RESULTS
    Dev->>Test: Run end-to-end tests
    Test-->>Dev: Verify results match expectations
```

Sources: [tests/test_end_to_end.py:16-21](), [tests/test_end_to_end.py:24-52]()

### Modifying a Training Algorithm

Development Flow for New Trainers
```mermaid
sequenceDiagram
    participant "Developer" as Dev
    participant "Trainer" as T
    participant "Test" as Test
    
    Dev->>T: Modify trainer algorithm
    Dev->>Test: Update expected results if needed
    Dev->>Test: Run end-to-end tests
    Test-->>Dev: Verify results match expectations
```

Sources: [tests/test_end_to_end.py:8-9](), [tests/test_end_to_end.py:124-167]()

### Experiment Tracking

The system supports Weights & Biases (wandb) for experiment tracking:

1. Install wandb: `pip install wandb`
2. Log in: `wandb login`
3. Set the `wandb_name` parameter in your trainer configuration:
   ```python
   "wandb_name": f"CustomTrainer-{MODEL_NAME}-{submodule_name}"
   ```
4. Run your training and monitor experiments in the wandb dashboard

Sources: [tests/test_end_to_end.py:138](), [tests/test_end_to_end.py:162](), [.gitignore:162]()

### Development Tips

1. **Deterministic Testing**: For fully deterministic results, use PyTorch 2.5.1 and nnsight 0.3.7 as noted in the test file comments
2. **Resource Management**: The tests are designed to run on a GPU with at least 24GB memory - adjust batch sizes for different hardware
3. **Contribution Workflow**:
   - Fork repository and create a feature branch
   - Make changes and ensure tests pass
   - Add tests for new functionality
   - Submit a pull request

Sources: [tests/test_end_to_end.py:65-69]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_end_to_end.py](tests/test_end_to_end.py)

</details>



This document describes the testing framework used in the Dictionary Learning repository. The testing approach focuses on end-to-end testing of the sparse autoencoder training and evaluation pipeline, ensuring the system works correctly as a whole.

For information on using the trained models and evaluation metrics, see [Evaluation Metrics](#3.4) and [Using Pretrained Dictionaries](#3.3).

## Overview

The Dictionary Learning codebase employs an end-to-end testing approach rather than extensive unit testing. The tests verify that the entire pipeline - from extracting activations to training autoencoders and evaluating their performance - works correctly and produces expected results.

```mermaid
flowchart TD
    A["Test Configuration"] --> B["test_sae_training()"]
    A --> C["test_evaluation()"]
    B -->|"Verifies"| D["Training Pipeline"]
    C -->|"Verifies"| E["Evaluation Pipeline"]
    D --> F["Trained Models"]
    F --> C
    C --> G["Evaluation Results"]
    G -->|"Compare with"| H["Expected Results"]
```

Sources: [tests/test_end_to_end.py:1-261]()

## Test Configuration

The testing framework uses a predefined set of configuration parameters to ensure consistent and reproducible tests. These parameters include:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `MODEL_NAME` | `"EleutherAI/pythia-70m-deduped"` | Language model used for testing |
| `LAYER` | `3` | Model layer from which activations are extracted |
| `DATASET_NAME` | `"monology/pile-uncopyrighted"` | Dataset used for generating activations |
| `RANDOM_SEED` | `42` | Seed for random number generation |
| `DEVICE` | `"cuda:0"` | Device for computation |
| `SAVE_DIR` | `"./test_data"` | Directory for saving trained models |
| `EVAL_TOLERANCE` | `0.01` | Tolerance for comparing evaluation results |

The test configuration also includes expected results for different autoencoder architectures, which serve as a baseline for validating test outcomes.

Sources: [tests/test_end_to_end.py:24-62]()

## End-to-End Testing Flow

The testing framework tests two main aspects of the system:

```mermaid
sequenceDiagram
    participant TC as Test Configuration
    participant LM as Language Model
    participant AB as ActivationBuffer
    participant TS as trainSAE Function
    participant TR as Trainers (Standard/TopK)
    participant SAE as Sparse AutoEncoders
    participant EV as Evaluation
    participant ER as Expected Results

    Note over TC, ER: test_sae_training()
    TC->>LM: Configure model
    TC->>AB: Configure activation buffer
    AB->>LM: Extract activations
    TC->>TS: Configure training
    TS->>TR: Train autoencoders
    TR->>SAE: Update weights
    SAE->>SAE: Save trained models

    Note over TC, ER: test_evaluation()
    TC->>LM: Configure model
    TC->>AB: Configure activation buffer
    AB->>LM: Extract activations
    TC->>SAE: Load trained models
    SAE->>EV: Run evaluation
    EV->>ER: Compare with expected results
    ER->>TC: Assert within tolerance
```

Sources: [tests/test_end_to_end.py:65-261]()

## SAE Training Test

The `test_sae_training()` function tests the training process of sparse autoencoders. It:

1. Initializes a language model (`LanguageModel` from nnsight)
2. Configures an activation buffer to extract and batch activations
3. Sets up trainer configurations for different autoencoder types
4. Calls the `trainSAE` function to train the autoencoders
5. Verifies that the correct number of trained models are saved

```mermaid
classDiagram
    class test_sae_training {
        +Initialize random seeds
        +Setup language model
        +Configure activation buffer
        +Create trainer configs
        +Call trainSAE
        +Verify saved models
    }

    class TrainerConfig {
        +trainer: Trainer class
        +dict_class: AutoEncoder class
        +activation_dim: int
        +dict_size: int
        +lr: float
        +steps: int
        +device: str
        +other parameters...
    }

    class ActivationBuffer {
        +generator: Dataset
        +model: LanguageModel
        +submodule: Model layer
        +n_ctxs: int
        +ctx_len: int
        +batch_sizes: int
        +device: str
    }

    test_sae_training --> "1" ActivationBuffer: creates
    test_sae_training --> "2" TrainerConfig: creates
    test_sae_training --> trainSAE: calls
```

Key test parameters include:
- Context length: 128 tokens
- LLM batch size: 512 samples
- SAE batch size: 8192 tokens
- Training steps: Based on total tokens (10M) / batch size
- Two autoencoder types tested: `AutoEncoderTopK` and `AutoEncoder`
- Two trainer types tested: `TopKTrainer` and `StandardTrainer`

Sources: [tests/test_end_to_end.py:65-191]()

## Evaluation Test

The `test_evaluation()` function tests the evaluation of trained autoencoders. It:

1. Loads the trained autoencoder models
2. Creates a new activation buffer with test data
3. Calls the `evaluate` function for each model
4. Compares the evaluation results with expected values
5. Asserts that differences are within the specified tolerance

```mermaid
flowchart TD
    A["test_evaluation()"] --> B["Load trained models"]
    A --> C["Create test activation buffer"]
    B --> D["For each model"]
    D --> E["Run evaluate() function"]
    E --> F["Get evaluation metrics"]
    F --> G["Compare with EXPECTED_RESULTS"]
    G --> H{Within tolerance?}
    H -->|Yes| I["Test passes"]
    H -->|No| J["Test fails"]
```

The evaluation test verifies several metrics:
- L2 loss (reconstruction error)
- L1 loss (sparsity measure)
- L0 (number of active features)
- Fraction of variance explained
- Cosine similarity
- L2 ratio
- Relative reconstruction bias
- Loss metrics (original, reconstructed, zero)
- Fraction recovered
- Fraction alive

Sources: [tests/test_end_to_end.py:192-261]()

## Expected Results

The testing framework uses a predefined set of expected results (`EXPECTED_RESULTS`) for each autoencoder type. These results define the expected values for various evaluation metrics and serve as a baseline for validating test outcomes.

For example, for `AutoEncoderTopK`, the expected L2 loss is approximately 4.36, and the expected fraction of variance explained is approximately 0.958.

The test compares actual evaluation results with these expected values and asserts that the differences are within the specified tolerance (`EVAL_TOLERANCE`), which is set to 0.01.

Sources: [tests/test_end_to_end.py:24-53](), [tests/test_end_to_end.py:247-260]()

## Code to Test Integration

The testing framework integrates with key components of the Dictionary Learning codebase:

```mermaid
classDiagram
    class test_end_to_end {
        +test_sae_training()
        +test_evaluation()
        +EXPECTED_RESULTS
        +DEVICE
        +SAVE_DIR
        +MODEL_NAME
        +RANDOM_SEED
        +LAYER
        +DATASET_NAME
        +EVAL_TOLERANCE
    }
    
    class trainSAE {
        +data: ActivationBuffer
        +trainer_configs: list
        +steps: int
        +save_steps: int
        +save_dir: str
    }
    
    class Trainer {
        +train_step()
    }
    
    class StandardTrainer {
        +train_step()
    }
    
    class TopKTrainer {
        +train_step()
    }
    
    class AutoEncoder {
        +encode()
        +decode()
        +forward()
    }
    
    class AutoEncoderTopK {
        +encode()
        +decode()
        +forward()
    }
    
    class ActivationBuffer {
        +__iter__()
        +refresh()
    }
    
    class evaluate {
        +dictionary: AutoEncoder
        +buffer: ActivationBuffer
        +context_length: int
        +llm_batch_size: int
        +device: str
        +n_batches: int
    }
    
    test_end_to_end --> trainSAE: uses
    test_end_to_end --> evaluate: uses
    test_end_to_end --> ActivationBuffer: creates
    trainSAE --> Trainer: configures
    Trainer <|-- StandardTrainer
    Trainer <|-- TopKTrainer
    trainSAE --> AutoEncoder: creates
    AutoEncoder <|-- AutoEncoderTopK
    evaluate --> AutoEncoder: evaluates
```

Sources: [tests/test_end_to_end.py:1-21]()

## Executing the Tests

The end-to-end tests can be run using a standard test runner like pytest. As noted in the code comments, the tests take approximately 2 minutes to run on an RTX 3090 GPU.

For full determinism, the tests should be run with specific library versions:
- PyTorch 2.5.1
- nnsight 0.3.7

The comment in the code mentions that results may slightly vary with different library versions, which is why a tolerance value is used when comparing results.

Sources: [tests/test_end_to_end.py:65-69]()

## Extending the Testing Framework

To extend the testing framework with new autoencoder architectures or training methods:

1. Add expected results for the new architecture to the `EXPECTED_RESULTS` dictionary
2. Add appropriate trainer configurations to the `trainer_configs` list in `test_sae_training()`
3. Ensure the new architecture properly integrates with the existing evaluation function

When extending tests, it's important to:
- Maintain determinism through proper seed setting
- Use consistent dataset and model configurations
- Establish reliable expected results for new architectures
- Consider computational resources required for testing

Sources: [tests/test_end_to_end.py:24-53](), [tests/test_end_to_end.py:122-168]()

---

# Page: Example Workflows

# Example Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tests/test_end_to_end.py](tests/test_end_to_end.py)

</details>



## Purpose and Scope

This document provides concrete examples of common workflows for training, evaluating, and using sparse autoencoders (SAEs) for dictionary learning on neural network activations. These workflows build upon the concepts introduced in the [Usage Guide](#3) section, providing step-by-step examples of how to implement dictionary learning in practice. For specific details on training parameters or using pretrained dictionaries, see [Training Sparse Autoencoders](#3.2) and [Using Pretrained Dictionaries](#3.3) respectively.

## Basic SAE Training Workflow

### Overview Diagram

```mermaid
flowchart TD
    subgraph "1. Data Preparation"
        A["Text Data Generator"] --> B["nnsight LanguageModel"]
    end
    
    subgraph "2. Activation Extraction"
        B --> |"Access Model Layer"| C["Submodule (e.g., MLP)"]
        C --> |"Extract Activations"| D["ActivationBuffer"]
    end
    
    subgraph "3. SAE Training"
        D --> |"Provide Batched Activations"| E["trainSAE Function"]
        F["Trainer Configuration"] --> E
        E --> |"Train Dictionary"| G["AutoEncoder"]
    end
    
    subgraph "4. Dictionary Saving"
        G --> |"Save State Dict"| H["Trained Dictionary (.pt)"]
        G --> |"Save Config"| I["Configuration (.json)"]
    end
```

Sources: [README.md:53-126]()

### Implementation Example

The basic workflow for training a sparse autoencoder involves:

1. **Setting up the model and submodule**:
   - Load a language model using `nnsight`
   - Identify the submodule of interest (e.g., an MLP layer)

2. **Creating an activation buffer**:
   - Set up a data generator for text examples
   - Initialize an `ActivationBuffer` to collect activations from the submodule

3. **Configuring the trainer**:
   - Define hyperparameters for training (learning rate, dictionary size, etc.)
   - Select an appropriate trainer class (e.g., `StandardTrainer`)

4. **Training the sparse autoencoder**:
   - Use the `trainSAE` function to train the dictionary
   - Save the trained dictionary for later use

The following implementation demonstrates these steps:

```mermaid
sequenceDiagram
    participant D as Data Generator
    participant M as nnsight.LanguageModel
    participant AB as ActivationBuffer
    participant TS as trainSAE
    participant AE as AutoEncoder
    
    Note over D,AE: Basic SAE Training Workflow
    
    D->>M: Feed text data
    M->>AB: Extract activations from submodule
    Note over AB: Buffer stores activations and yields batches
    AB->>TS: Provide batched activations
    Note over TS: Configure with StandardTrainer
    TS->>AE: Train dictionary
    Note over AE: AutoEncoder with sparse features
    AE->>TS: Return trained dictionary
```

Sources: [README.md:73-121](), [tests/test_end_to_end.py:65-169]()

## Advanced Training Workflows

### Training Different SAE Architectures

The repository supports multiple SAE architectures, each with its own training protocol. This workflow shows how to train different types of SAEs by configuring the appropriate trainer.

```mermaid
flowchart TD
    subgraph "SAE Architecture Selection"
        A["Choose SAE Architecture"] --> B{"Select Architecture Type"}
        B -->|"Standard SAE"| C1["AutoEncoder + StandardTrainer"]
        B -->|"Gated SAE"| C2["GatedAutoEncoder + GatedSAETrainer"]
        B -->|"TopK SAE"| C3["AutoEncoderTopK + TopKSAETrainer"]
        B -->|"Batch TopK SAE"| C4["AutoEncoderTopK + BatchTopKSAETrainer"]
        B -->|"JumpReLU SAE"| C5["JumpReluAutoEncoder + JumpReluTrainer"]
    end
    
    subgraph "Configuration"
        C1 & C2 & C3 & C4 & C5 --> D["Configure Trainer Parameters"]
        D --> E["Create trainer_configs List"]
    end
    
    subgraph "Training"
        E --> F["Pass to trainSAE"]
        G["ActivationBuffer"] --> F
        F --> H["Trained Dictionary"]
    end
```

Sources: [README.md:53-67](), [tests/test_end_to_end.py:124-169]()

### Training with Advanced Features

The system supports several advanced training features that can be configured through the trainer:

```mermaid
flowchart TD
    subgraph "Advanced Training Features"
        A["Configure Advanced Features"] --> B["Neuron Resampling"]
        A --> C["Learning Rate Warmup"]
        A --> D["Sparsity Penalty Warmup"]
        A --> E["Learning Rate Decay"]
        A --> F["Activation Normalization"]
    end
    
    subgraph "Configuration Parameters"
        B --> |"Set resample_steps"| G["trainer_cfg"]
        C --> |"Set warmup_steps"| G
        D --> |"Set sparsity_warmup_steps"| G
        E --> |"Set decay_start"| G
        F --> |"Set normalize_activations=True"| H["trainSAE"]
    end
    
    G --> H
    H --> I["Trained SAE with Advanced Features"]
```

Sources: [README.md:122-128](), [tests/test_end_to_end.py:89-99]()

## Evaluation Workflow

After training a dictionary, it's crucial to evaluate its performance. The evaluation workflow measures how well the dictionary captures the underlying features of the neural network activations.

```mermaid
flowchart TD
    subgraph "1. Prepare Evaluation Data"
        A["Text Data Generator"] --> B["ActivationBuffer"]
    end
    
    subgraph "2. Load Dictionary"
        C["Dictionary Path"] --> D["load_dictionary Function"]
        D --> E["Loaded Dictionary"]
    end
    
    subgraph "3. Evaluate Dictionary"
        B --> F["evaluate Function"]
        E --> F
        F --> G["Evaluation Metrics"]
    end
    
    subgraph "4. Analyze Results"
        G --> H1["MSE Loss"]
        G --> H2["L1 Loss"]
        G --> H3["L0 (Sparsity)"]
        G --> H4["% Neurons Alive"]
        G --> H5["% CE Loss Recovered"]
    end
```

Sources: [README.md:147-193](), [tests/test_end_to_end.py:192-260]()

The evaluation process returns a comprehensive set of metrics that characterize the dictionary's performance:

| Metric | Description |
|--------|-------------|
| MSE loss | Average squared L2 distance between activations and reconstructions |
| L1 loss | Measure of the autoencoder's sparsity |
| L0 | Average number of features active above a random token |
| % Neurons alive | Fraction of dictionary features active on at least one token |
| CE diff | Difference in cross-entropy loss with reconstructed activations |
| % CE loss recovered | Percentage of cross-entropy loss recovered with reconstructions |

Sources: [README.md:150-156]()

## End-to-End Example Workflow

Below is a complete end-to-end workflow that demonstrates the entire process from data preparation to dictionary evaluation.

```mermaid
flowchart TD
    subgraph "Setup"
        A["Import Libraries"] --> B["Set Configuration Parameters"]
        B --> C["Initialize Language Model"]
        C --> D["Select Submodule for Dictionary Learning"]
    end
    
    subgraph "Data Preparation"
        E["Create Text Data Generator"] --> F["Initialize ActivationBuffer"]
        D --> F
    end
    
    subgraph "Training Configuration"
        G1["Configure StandardTrainer"] --> H["Create trainer_configs List"]
        G2["Configure TopKTrainer"] --> H
    end
    
    subgraph "Dictionary Training"
        F --> I["Call trainSAE Function"]
        H --> I
        I --> J["Save Trained Dictionaries"]
    end
    
    subgraph "Dictionary Evaluation"
        J --> K["Load Trained Dictionaries"]
        F --> L["Call evaluate Function"]
        K --> L
        L --> M["Compare Results with Expected Metrics"]
    end
    
    B --> G1
    B --> G2
```

Sources: [tests/test_end_to_end.py:65-260]()

### Implementation Details

The complete workflow typically involves:

1. **Setup**: Configure devices, model names, random seeds, and other parameters
2. **Model Initialization**: Load the target language model using `nnsight`
3. **Data Configuration**: Set batch sizes and context lengths for efficient processing
4. **SAE Configuration**: Define parameters like expansion factor, sparsity, and training steps
5. **Activation Buffer Setup**: Create a buffer to store and batch activations
6. **Trainer Configuration**: Configure one or more trainers with appropriate hyperparameters
7. **Training**: Call `trainSAE` to train the dictionaries
8. **Evaluation**: Load the trained dictionaries and evaluate their performance

This workflow can be observed in the test suite, particularly in the `test_sae_training` and `test_evaluation` functions, which provide a comprehensive demonstration of training and evaluating SAEs.

Sources: [tests/test_end_to_end.py:65-260]()

## Using Multiple SAE Architectures in a Single Run

A powerful feature of the system is the ability to train multiple SAE architectures in a single run, allowing for direct comparison of different approaches.

```mermaid
sequenceDiagram
    participant AB as ActivationBuffer
    participant CF as trainer_configs List
    participant TS as trainSAE Function
    participant AE1 as Standard SAE
    participant AE2 as TopK SAE
    participant EV as evaluate Function
    
    Note over AB,EV: Multiple Architecture Training Workflow
    
    CF->>CF: Add StandardTrainer config
    CF->>CF: Add TopKTrainer config
    AB->>TS: Provide activations
    CF->>TS: Provide multiple trainer configs
    TS->>AE1: Train Standard SAE
    TS->>AE2: Train TopK SAE
    TS->>TS: Save both SAEs
    AB->>EV: Provide test activations 
    AE1->>EV: Evaluate Standard SAE
    AE2->>EV: Evaluate TopK SAE
    EV->>EV: Compare performance metrics
```

Sources: [tests/test_end_to_end.py:124-169](), [tests/test_end_to_end.py:192-260]()

In the example workflow shown in the test suite, both a standard SAE (`AutoEncoder` with `StandardTrainer`) and a TopK SAE (`AutoEncoderTopK` with `TopKTrainer`) are trained on the same activation data, and their performance is then evaluated and compared.

## Using Pretrained Dictionaries Workflow

For applications where training a new dictionary is not necessary, the system provides a simple workflow for using pretrained dictionaries.

```mermaid
flowchart TD
    subgraph "Download Pretrained Dictionaries"
        A["Run pretrained_dictionary_downloader.sh"] --> B["Downloaded Dictionary Files"]
        B --> C1["ae.pt (Dictionary Weights)"]
        B --> C2["config.json (Configuration)"]
    end
    
    subgraph "Load Dictionary"
        C1 --> D["AutoEncoder.from_pretrained()"]
        D --> E["Loaded Dictionary"]
    end
    
    subgraph "Use Dictionary"
        F["Neural Network Activations"] --> G{"Dictionary Operations"}
        E --> G
        G -->|"encode()"| H["Extract Features"]
        G -->|"decode()"| I["Reconstruct Activations"]
        G -->|"forward()"| J["Get Features & Reconstructions"]
    end
```

Sources: [README.md:16-36](), [README.md:132-139]()

The workflow for using pretrained dictionaries is straightforward:

1. **Download dictionaries** using the provided script
2. **Load the dictionary** using the appropriate `from_pretrained` method
3. **Use the dictionary** to encode activations, decode features, or perform both operations

This workflow is particularly useful for researchers who want to analyze a model using existing dictionaries rather than training their own.

Sources: [README.md:16-36]()