<!-- source: DeepWiki mcp.deepwiki.com · repo saprmarks/dictionary_learning · page 1 Overview · fetched 2026-11-28 -->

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

