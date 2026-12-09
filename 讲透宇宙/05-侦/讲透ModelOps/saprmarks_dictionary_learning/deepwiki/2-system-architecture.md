<!-- source: DeepWiki mcp.deepwiki.com · repo saprmarks/dictionary_learning · page 2 System Architecture · fetched 2026-11-28 -->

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

