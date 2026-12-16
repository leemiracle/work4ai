# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a technical introduction to the ELECTRA repository, which implements the ELECTRA (Efficiently Learning an Encoder that Classifies Token Replacements Accurately) approach to language representation learning. It explains the core concepts, architecture, and workflow of the ELECTRA system, serving as a starting point for understanding how the codebase is organized and how different components interact.

The ELECTRA repository contains code for pre-training transformer models using a novel discriminative approach, as well as fine-tuning these models on downstream NLP tasks. The codebase also supports Electric, a variant of ELECTRA based on energy-based models. For specific details on pre-training, see [Pre-training Pipeline](#2), and for fine-tuning, see [Fine-tuning Pipeline](#3).

## ELECTRA Approach

ELECTRA introduces a more efficient pre-training method for language models compared to the masked language modeling (MLM) approach used by BERT. Instead of training a model to predict masked tokens directly, ELECTRA uses a two-model system:

1. A **generator** model that proposes replacements for masked tokens
2. A **discriminator** model that learns to distinguish between original tokens and generator-replaced tokens

This approach provides a learning signal for all tokens in the input, rather than just the masked tokens (typically 15% in BERT), resulting in more efficient training.

```mermaid
flowchart LR
    A["Raw Text Input"] --> B["Masking"]
    B --> C["Generator"]
    C --> D["Token Replacements"]
    D --> E["Discriminator"]
    E --> F["Real/Fake Classification"]
    
    subgraph "ELECTRA Pre-training"
        B
        C
        D
        E
        F
    end
```

Sources: [README.md:3-7]()

## System Architecture Overview

The ELECTRA system consists of several interconnected components that handle different aspects of the pre-training and fine-tuning processes:

```mermaid
flowchart TD
    subgraph "Data Processing"
        DP1["build_pretraining_dataset.py"]
        DP2["build_openwebtext_pretraining_dataset.py"]
    end
    
    subgraph "Configuration"
        C1["configure_pretraining.py"]
        C2["configure_finetuning.py"]
    end
    
    subgraph "Pre-training"
        PT["run_pretraining.py"]
        PTH["pretrain_helpers.py"]
    end
    
    subgraph "Fine-tuning"
        FT["run_finetuning.py"]
        FTT1["classification_tasks.py"]
        FTT2["qa_tasks.py"]
        FTT3["tagging_tasks.py"]
    end
    
    subgraph "Model Core"
        M["modeling.py"]
    end
    
    DP1 & DP2 --> PT
    C1 --> DP1 & DP2 & PT
    C2 --> FT
    PT --> FT
    M --> PT & FT
    FT --> FTT1 & FTT2 & FTT3
```

Sources: [README.md:38-47](), [README.md:48-85](), [README.md:92-108]()

## Pre-training and Fine-tuning Workflow

The end-to-end workflow in ELECTRA involves pre-processing text data, pre-training the models, and then fine-tuning on downstream tasks:

```mermaid
flowchart LR
    A["Raw Text"] --> B["build_pretraining_dataset.py"]
    B -->|"TFRecord Files"| C["run_pretraining.py"]
    C -->|"Pre-trained Model"| D["run_finetuning.py"]
    D --> E1["Classification Tasks"]
    D --> E2["Question Answering"]
    D --> E3["Sequence Tagging"]
    
    F["configure_pretraining.py"] --> B
    F --> C
    G["configure_finetuning.py"] --> D
```

Sources: [README.md:38-47](), [README.md:48-57](), [README.md:92-97]()

## Code Structure and Key Components

The ELECTRA codebase is organized around several key components that implement different aspects of the pre-training and fine-tuning workflow:

| Component | Primary Files | Purpose |
|-----------|---------------|---------|
| Data Processing | `build_pretraining_dataset.py`, `build_openwebtext_pretraining_dataset.py` | Convert raw text into TFRecord format suitable for pre-training |
| Configuration | `configure_pretraining.py`, `configure_finetuning.py` | Define hyperparameters and settings for pre-training and fine-tuning |
| Pre-training | `run_pretraining.py` | Implement the ELECTRA pre-training procedure with generator and discriminator |
| Fine-tuning | `run_finetuning.py` | Adapt pre-trained models to downstream tasks |
| Task Implementations | Files in `finetune/` directory | Implement specific downstream tasks (classification, QA, sequence tagging) |
| Model Architecture | `model/modeling.py` | Define the transformer architecture used by ELECTRA |

Sources: [README.md:31-36](), [README.md:38-85](), [README.md:92-151]()

### ELECTRA Pre-training Architecture

The core innovation in ELECTRA is its pre-training architecture, which uses a generator-discriminator setup:

```mermaid
flowchart TD
    subgraph "ELECTRA Pre-training Model"
        A["Input Text"] --> B["Masked Text"]
        B --> C["Generator"]
        C --> D["Generated Replacements"]
        
        A --> E["Original Text"]
        D --> F["Text with Replaced Tokens"]
        
        F --> G["Discriminator"]
        G --> H["Token Classification (Real/Fake)"]
        
        I["Generator Loss"] --> C
        H --> J["Discriminator Loss"]
    end
    
    K["PretrainingModel Class"] --- A
    L["BertModel (Generator)"] --- C
    M["BertModel (Discriminator)"] --- G
```

The generator is typically smaller than the discriminator and learns to predict masked tokens (like BERT), while the discriminator learns to determine whether each token in the input was original or replaced by the generator.

Sources: [README.md:3-7](), [README.md:48-51]()

### Configuration System

ELECTRA uses a comprehensive configuration system to manage hyperparameters and settings:

```mermaid
flowchart TD
    A["PretrainingConfig"] --> B["Model Settings"]
    A --> C["Training Parameters"]
    A --> D["Data Paths"]
    
    E["FinetuningConfig"] --> F["Task Settings"]
    E["FinetuningConfig"] --> G["Model Parameters"]
    E["FinetuningConfig"] --> H["Training Parameters"]
    
    I["configure_pretraining.py"] --> A
    J["configure_finetuning.py"] --> E
    
    K["Command Line Arguments"] --> I & J
    L["JSON Configuration"] --> I & J
```

Configuration is specified through JSON objects or files that define all aspects of model training and evaluation.

Sources: [README.md:52-53](), [README.md:96-97]()

## Available Models and Performance

ELECTRA is available in three pre-trained model sizes:

| Model | Layers | Hidden Size | Parameters | GLUE Score (Test) |
|-------|--------|-------------|------------|-------------------|
| ELECTRA-Small | 12 | 256 | 14M | 77.4 |
| ELECTRA-Base | 12 | 768 | 110M | 82.7 |
| ELECTRA-Large | 24 | 1024 | 335M | 85.2 |

These models can be used directly for fine-tuning on downstream tasks. ELECTRA-Base scores better than BERT-Large on GLUE, despite having fewer parameters, demonstrating the efficiency of the ELECTRA approach.

Sources: [README.md:15-27](), [README.md:154-162]()

## ELECTRA vs Electric

The repository also includes Electric, a variant of ELECTRA inspired by energy-based models:

- **ELECTRA**: Trains a discriminator to detect "fake" tokens replaced by a generator
- **Electric**: Views ELECTRA as a "negative sampling" cloze model and provides a more principled approach
- Electric can efficiently produce pseudo-likelihood scores for text, useful for tasks like re-ranking outputs of speech recognition or machine translation systems

To use Electric instead of ELECTRA, configure the pre-training hyperparameters to use `"electra_objective": false` and `"electric_objective": true`.

Sources: [README.md:11](), [README.md:166-168]()

---

# Page: What is ELECTRA?

# What is ELECTRA?

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run_pretraining.py](run_pretraining.py)

</details>



## Purpose and Scope

This document provides an overview of ELECTRA (Efficiently Learning an Encoder that Classifies Token Replacements Accurately), explaining its core approach to language representation learning and how it differs from other pre-training methods. For details on the repository structure, see [Repository Structure](#1.2), and for implementation specifics of the pre-training process, see [The Pre-training Process](#2.3).

## ELECTRA at a Glance

ELECTRA is a method for self-supervised language representation learning that trains transformer neural networks more efficiently than previous approaches. The key innovation is that ELECTRA learns by detecting "fake" input tokens rather than predicting masked tokens, enabling it to learn from all input tokens instead of just the masked ones.

Sources: [README.md:3-7]()

## Core Concept: Replaced Token Detection

Unlike masked language modeling approaches like BERT, which train models to predict the identity of masked tokens, ELECTRA uses a novel pre-training task called **Replaced Token Detection**:

```mermaid
flowchart LR
    A["Original Sentence"] --> B["Masked Sentence"]
    B --> C["Generator"]
    C --> D["Sentence with\nReplaced Tokens"]
    D --> E["Discriminator"]
    E --> F["Token Classification\n(Real or Fake)"]
```

**Title: ELECTRA's Replaced Token Detection Approach**

The process works in several steps:
1. Some tokens in the input text are masked (similar to BERT)
2. A generator model predicts replacements for the masked tokens
3. The masked tokens are replaced with the generator's predictions
4. A discriminator model learns to distinguish between original tokens and replaced tokens

This approach allows ELECTRA to:
- Learn from all tokens in the input, not just the masked ones
- Use compute more efficiently than masked language modeling
- Achieve stronger results with the same computational budget

Sources: [README.md:5-7](), [run_pretraining.py:17-39]()

## Generator-Discriminator Architecture

ELECTRA employs a two-model architecture inspired by GANs (Generative Adversarial Networks), but with a critical difference in how the models interact:

```mermaid
flowchart TD
    subgraph "Architecture Components"
        A["Input Text"] --> B["Masking Module\n(pretrain_helpers.mask)"]
        B --> C["Masked Input"]
        
        subgraph "Generator"
            C --> D["Transformer Encoder\n(modeling.BertModel)"]
            D --> E["MLM Head\n(_get_masked_lm_output)"]
        end
        
        E --> F["Token Replacement\n(_get_fake_data)"]
        
        subgraph "Discriminator"
            F --> G["Transformer Encoder\n(modeling.BertModel)"]
            G --> H["Binary Classifier\n(_get_discriminator_output)"]
        end
        
        MLM["Generator Loss"] --> D
        RTD["Discriminator Loss"] --> G
    end
```

**Title: ELECTRA's Generator-Discriminator Implementation**

Key characteristics:
- The generator is trained with a masked language modeling (MLM) objective
- The discriminator is trained to classify tokens as original or replaced
- The generator can be smaller than the discriminator for efficiency
- Both models share the same architecture (transformer encoders) but with different parameters
- Both models can be trained jointly with a combined loss function

Sources: [run_pretraining.py:37-109](), [run_pretraining.py:163-182](), [run_pretraining.py:183-218]()

## Comparison with Traditional Pre-training

ELECTRA's approach differs from traditional masked language modeling (MLM) in several important ways:

```mermaid
flowchart LR
    subgraph "BERT (Masked Language Modeling)"
        A1["Input with [MASK]"] --> B1["Transformer"]
        B1 --> C1["Predict masked tokens"]
        C1 --> D1["Loss on ~15% of tokens"]
    end
    
    subgraph "ELECTRA (Replaced Token Detection)"
        A2["Input with [MASK]"] --> B2["Generator"]
        B2 --> C2["Replace tokens"]
        C2 --> D2["Discriminator"]
        D2 --> E2["Classify all tokens (real/fake)"]
        E2 --> F2["Loss on 100% of tokens"]
    end
```

**Title: ELECTRA vs. BERT Pre-training Approaches**

| Aspect | BERT (MLM) | ELECTRA (RTD) |
|--------|------------|---------------|
| Training objective | Predict identity of masked tokens | Detect replaced tokens |
| Tokens contributing to learning | Only masked tokens (~15%) | All tokens (100%) |
| Model architecture | Single transformer | Generator + discriminator transformers |
| Compute efficiency | Lower | Higher |
| Signal per token | Stronger (harder task) | Weaker (easier task) but more signals |

Sources: [README.md:5-7](), [README.md:25-27]()

## Available Model Variants

ELECTRA comes in three standard sizes:

| Model | Layers | Hidden Size | Parameters | GLUE Score (test) |
|-------|--------|-------------|------------|-------------------|
| ELECTRA-Small | 12 | 256 | 14M | 77.4 |
| ELECTRA-Base | 12 | 768 | 110M | 82.7 |
| ELECTRA-Large | 24 | 1024 | 335M | 85.2 |

The model size affects both performance and computational requirements:
- ELECTRA-Small can be trained on a single GPU
- ELECTRA-Base matches or exceeds BERT-Large performance
- ELECTRA-Large achieves state-of-the-art results on tasks like SQuAD 2.0

Sources: [README.md:17-25]()

## Electric: An ELECTRA Variant

The repository also includes Electric, a variant of ELECTRA inspired by energy-based models:

- Electric views ELECTRA as a "negative sampling" cloze model
- It can efficiently produce pseudo-likelihood scores for text
- These scores can be used to re-rank outputs of speech recognition or machine translation systems
- It is implemented using the same codebase as ELECTRA with modified training objectives

To use Electric instead of ELECTRA, set `electra_objective: false` and `electric_objective: true` in the hyperparameters.

Sources: [README.md:11-11](), [README.md:167-168]()

## Technical Implementation

ELECTRA is implemented in the codebase as a `PretrainingModel` class that handles both the generator and discriminator models:

```mermaid
classDiagram
    class PretrainingModel {
        -_config: PretrainingConfig
        -_bert_config: BertConfig
        -mlm_output: SoftmaxOutput
        -total_loss: tensor
        +__init__(config, features, is_training)
        +_get_masked_lm_output()
        +_get_discriminator_output()
        +_get_fake_data()
    }
    
    class BertModel {
        +get_sequence_output()
        +get_embedding_table()
    }
    
    PretrainingModel --> BertModel : uses
```

**Title: Core Classes for ELECTRA Implementation**

The main components:
- `PretrainingModel`: Orchestrates the entire pre-training process
- `build_transformer()`: Creates transformer encoders for generator and discriminator
- `_get_masked_lm_output()`: Computes generator predictions and loss
- `_get_fake_data()`: Replaces masked tokens with generated tokens
- `_get_discriminator_output()`: Computes token classifications and loss

The pre-training process is executed by the `run_pretraining.py` script, which configures and trains the model according to specified hyperparameters.

Sources: [run_pretraining.py:37-162](), [run_pretraining.py:318-330](), [run_pretraining.py:392-436]()

## Key Benefits and Applications

ELECTRA offers several advantages over previous pre-training approaches:

1. **Computational Efficiency**: Achieves better results with the same compute budget
2. **Small-Scale Effectiveness**: Shows strong performance even when trained on a single GPU
3. **Downstream Performance**: Excels on tasks like:
   - Text classification (GLUE benchmarks)
   - Question answering (SQuAD)
   - Sequence tagging tasks

ELECTRA models can be fine-tuned for these downstream tasks using the same approach as other transformer-based models like BERT.

Sources: [README.md:5-9](), [README.md:25-27]()

## Summary

ELECTRA introduces a novel and efficient approach to pre-training language representation models through replaced token detection. By training a discriminator to detect tokens that have been replaced by a generator, ELECTRA learns more efficiently than traditional masked language modeling approaches. This innovation allows ELECTRA to achieve strong performance across various model sizes and computational budgets.

Sources: [README.md:3-11](), [README.md:25-27]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the ELECTRA repository's file and directory structure. It explains how the codebase is organized, the purpose of key files and directories, and how they interact during pre-training and fine-tuning workflows. For details on the ELECTRA method itself, see [What is ELECTRA?](#1.1), and for instructions on using the code, see [Quick Start Guide](#1.3).

## High-Level Directory Organization

The ELECTRA repository is organized into a flat structure with specialized modules for different aspects of the system:

```mermaid
graph TD
    A["ELECTRA Repository Root"] --> B["pretrain/"]
    A --> C["finetune/"]
    A --> D["model/"]
    A --> E["Main Python Scripts"]
    
    B --> B1["pretrain_data.py"]
    B --> B2["pretrain_helpers.py"]
    B --> B3["pretrain_utils.py"]
    
    C --> C1["classification/"]
    C --> C2["qa/"]
    C --> C3["tagging/"]
    C --> C4["task.py"]
    C --> C5["task_builder.py"]
    C --> C6["scorer.py"]
    C --> C7["feature_spec.py"]
    
    D --> D1["modeling.py"]
    D --> D2["optimization.py"]
    D --> D3["tokenization.py"]
    D --> D4["layers.py"]
    
    E --> E1["run_pretraining.py"]
    E --> E2["run_finetuning.py"]
    E --> E3["configure_pretraining.py"]
    E --> E4["configure_finetuning.py"]
    E --> E5["build_pretraining_dataset.py"]
    E --> E6["build_openwebtext_pretraining_dataset.py"]
```

Sources: [README.md:38-47](), [README.md:48-56](), [README.md:92-107]()

## Core Files and Their Purposes

The repository is designed around several main Python scripts that handle different stages of the ELECTRA workflow:

| File | Purpose |
|------|---------|
| `build_pretraining_dataset.py` | Processes raw text into TFRecord files for pre-training |
| `build_openwebtext_pretraining_dataset.py` | Specialized processor for the OpenWebText corpus |
| `configure_pretraining.py` | Defines configuration options and hyperparameters for pre-training |
| `configure_finetuning.py` | Defines configuration options and hyperparameters for fine-tuning |
| `run_pretraining.py` | Handles the ELECTRA pre-training process |
| `run_finetuning.py` | Manages fine-tuning and evaluation on downstream tasks |
| `README.md` | Contains documentation and instructions for using the code |

Sources: [README.md:38-47](), [README.md:48-56](), [README.md:92-107]()

## Module Structure

The codebase is organized into three primary modules:

### 1. `model/` Module

Contains the core model architecture implementation:

```mermaid
graph TD
    A["model/"] --> B["modeling.py"]
    A --> C["optimization.py"]
    A --> D["tokenization.py"]
    A --> E["layers.py"]
    
    B --> F["BertModel"]
    B --> G["BertConfig"]
    B --> H["ElectraModel"]
    
    C --> I["AdamWeightDecayOptimizer"]
    C --> J["create_optimizer"]
    
    D --> K["FullTokenizer"]
    D --> L["WordpieceTokenizer"]
    
    E --> M["Transformer Components"]
```

The `model/` directory contains the core transformer architecture used by both the generator and discriminator, along with tokenization and optimization utilities.

Sources: [README.md:31-35]()

### 2. `pretrain/` Module

Focuses on the pre-training phase of ELECTRA:

```mermaid
graph TD
    A["pretrain/"] --> B["pretrain_data.py"]
    A --> C["pretrain_helpers.py"]
    A --> D["pretrain_utils.py"]
    
    B --> E["Inputs Class"]
    B --> F["Data Pipeline"]
    
    C --> G["Masking Functions"]
    C --> H["Generator-Discriminator Functions"]
    
    D --> I["Utility Functions"]
```

The `pretrain/` directory contains specialized code for implementing the ELECTRA pre-training approach, including the generator-discriminator framework and token masking logic.

Sources: [README.md:48-56](), [README.md:60-85]()

### 3. `finetune/` Module

Handles fine-tuning ELECTRA on downstream tasks:

```mermaid
graph TD
    A["finetune/"] --> B["classification/"]
    A --> C["qa/"]
    A --> D["tagging/"]
    A --> E["task.py"]
    A --> F["task_builder.py"]
    A --> G["scorer.py"]
    A --> H["feature_spec.py"]
    
    B --> I["ClassificationTask"]
    B --> J["GLUE Tasks"]
    
    C --> K["QATask"]
    C --> L["SQuAD/MRQA Tasks"]
    
    D --> M["TaggingTask"]
    D --> N["Chunking Task"]
    
    E --> O["Task Class"]
    
    F --> P["get_tasks"]
    
    G --> Q["Scorer Classes"]
    
    H --> R["FeatureSpec"]
```

The `finetune/` directory is organized into subdirectories for different task types (classification, question answering, sequence tagging) and contains abstract base classes that are extended for specific tasks.

Sources: [README.md:92-107](), [README.md:114-150]()

## Data Flow Architecture

The following diagram illustrates how data flows through the ELECTRA system, from raw text to fine-tuned models:

```mermaid
flowchart LR
    A["Raw Text"] -->|"build_pretraining_dataset.py"| B["TFRecord Files"]
    C["OpenWebText"] -->|"build_openwebtext_pretraining_dataset.py"| B
    
    B -->|"run_pretraining.py"| D["Pre-trained Model"]
    
    D -->|"run_finetuning.py"| E1["Classification Models"]
    D -->|"run_finetuning.py"| E2["QA Models"]
    D -->|"run_finetuning.py"| E3["Tagging Models"]
    
    F["configure_pretraining.py"] --> B
    F --> D
    
    G["configure_finetuning.py"] --> E1
    G --> E2
    G --> E3
    
    H["model/modeling.py"] --> D
    H --> E1 & E2 & E3
```

Sources: [README.md:38-56](), [README.md:92-107]()

## Pre-training Component Architecture

The following diagram shows the key components involved in the pre-training process:

```mermaid
flowchart TD
    A["run_pretraining.py"] --> B["PretrainingModel"]
    
    B --> C["Generator"]
    B --> D["Discriminator"]
    
    C --> E["model/modeling.py:BertModel"]
    D --> E
    
    F["pretrain/pretrain_data.py:Inputs"] --> B
    G["configure_pretraining.py:PretrainingConfig"] --> B
    
    C -->|"Generate Replacements"| H["Replaced Tokens"]
    H --> D
    D -->|"Detect Replacements"| I["RTD Loss"]
    
    J["TFRecord Files"] --> F
    
    K["pretrain/pretrain_helpers.py"] --> B
```

The pre-training architecture centers around the generator-discriminator framework that defines ELECTRA. The generator creates token replacements, and the discriminator learns to identify which tokens have been replaced.

Sources: [README.md:48-56](), [README.md:60-85]()

## Fine-tuning Component Architecture

The fine-tuning system is designed to support multiple task types through a common interface:

```mermaid
flowchart TD
    A["run_finetuning.py"] --> B["task_builder.py:get_tasks"]
    
    B -->|"Task Type"| C["ClassificationTask"]
    B -->|"Task Type"| D["QATask"]
    B -->|"Task Type"| E["TaggingTask"]
    
    C --> F["GLUE Tasks"]
    D --> G["SQuAD/MRQA Tasks"]
    E --> H["Chunking Task"]
    
    I["model/modeling.py:BertModel"] --> C & D & E
    
    J["configure_finetuning.py:FinetuningConfig"] --> A
    
    K["finetune/feature_spec.py:FeatureSpec"] --> C & D & E
    
    L["Pre-trained Model"] --> A
    
    M["finetune/scorer.py"] --> N["Evaluation Metrics"]
```

The fine-tuning architecture provides a flexible framework for adapting ELECTRA to different downstream tasks, with specialized implementations for classification, question answering, and sequence tagging.

Sources: [README.md:92-107](), [README.md:114-150]()

## Configuration System

The configuration system is a critical part of the ELECTRA repository, providing a flexible way to specify hyperparameters and training settings:

```mermaid
flowchart TD
    A["configure_pretraining.py:PretrainingConfig"] --> B["Model Size Defaults"]
    A --> C["Training Parameters"]
    A --> D["Data Paths"]
    
    E["configure_finetuning.py:FinetuningConfig"] --> F["Task Configurations"]
    E --> G["Training Parameters"]
    E --> H["Evaluation Settings"]
    
    I["Command Line Arguments"] --> A
    I --> E
    
    J["JSON Config Files"] --> A
    J --> E
```

The configuration system uses a hierarchical approach, with defaults based on model size that can be overridden through command-line arguments or configuration files.

Sources: [README.md:74-85](), [README.md:92-107]()

## Expected Directory Structure for Data and Models

When running the code, it expects a specific directory structure for storing data, models, and results:

```mermaid
graph TD
    A["$DATA_DIR/"] --> B["vocab.txt"]
    A --> C["pretrain_tfrecords/"]
    A --> D["models/"]
    A --> E["finetuning_data/"]
    
    C --> C1["pretrain_data.tfrecord*"]
    
    D --> D1["electra_small/"]
    D --> D2["electra_base/"]
    D --> D3["electra_large/"]
    
    D1 --> D1a["checkpoint"]
    D1 --> D1b["model.ckpt*"]
    D1 --> D1c["results/"]
    D1 --> D1d["finetuning_models/"]
    
    E --> E1["glue_tasks/"]
    E --> E2["squad/"]
    E --> E3["mrqa_tasks/"]
    E --> E4["chunk/"]
    
    E1 --> E1a["mnli/"]
    E1 --> E1b["cola/"]
    E1 --> E1c["sst/"]
```

The repository relies on this directory structure to locate data, save model checkpoints, and record results.

Sources: [README.md:48-56](), [README.md:92-107](), [README.md:109-146]()

## Adding Custom Extensions

The repository is designed to be extensible, particularly for adding new fine-tuning tasks:

```mermaid
flowchart TD
    A["Create New Task Class"] -->|"Inherit from"| B["ClassificationTask"]
    A -->|"Inherit from"| C["QATask"]
    A -->|"Inherit from"| D["TaggingTask"]
    
    A --> E["Register in task_builder.py"]
    
    E --> F["Use with run_finetuning.py"]
    
    G["Implement Data Processing"] -->|"Uses"| H["model/tokenization.py"]
```

To add new tasks, you create a new task class that inherits from one of the base classes, implement the required methods, and register it in the task builder.

Sources: [README.md:148-150]()

## Summary

The ELECTRA repository follows a modular design that separates different components of the NLP workflow:

1. **Data Processing**: Scripts for converting raw text to TFRecord format
2. **Configuration**: Flexible configuration systems for pre-training and fine-tuning
3. **Core Model**: Transformer architecture implementation in the `model/` directory
4. **Pre-training**: Implementation of the ELECTRA generator-discriminator approach
5. **Fine-tuning**: Framework for adapting ELECTRA to downstream tasks

This modular design makes the codebase flexible and extensible, allowing for customization at various levels while maintaining a coherent overall architecture.

Sources: [README.md:3-11]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This guide provides step-by-step instructions for using the ELECTRA codebase. It covers how to download and use pre-trained models, pre-train new ELECTRA models, and fine-tune them on downstream tasks. For a general overview of ELECTRA and what it does, see [Overview](#1), and for details on the repository structure, see [Repository Structure](#1.2).

## Setup and Requirements

ELECTRA requires the following dependencies:

- Python 3
- TensorFlow 1.15 
- NumPy
- scikit-learn and SciPy (for evaluation metrics)

First, define an environment variable for your data directory:

```bash
export DATA_DIR=/path/to/your/data/directory
```

This directory will contain all your data, models, and results.

Sources: [README.md:31-35]()

## Downloading and Using Pre-trained Models

ELECTRA offers three pre-trained models with different sizes:

| Model | Layers | Hidden Size | Parameters | GLUE score | Download |
| --- | --- | --- | --- | --- | --- |
| ELECTRA-Small | 12 | 256 | 14M | 77.4 | [link](https://storage.googleapis.com/electra-data/electra_small.zip) |
| ELECTRA-Base | 12 | 768 | 110M | 82.7 | [link](https://storage.googleapis.com/electra-data/electra_base.zip) |
| ELECTRA-Large | 24 | 1024 | 335M | 85.2 | [link](https://storage.googleapis.com/electra-data/electra_large.zip) |

To use a pre-trained model:

1. Download the model zip file
2. Extract it to your data directory under the `models` folder
3. The extracted model contains TensorFlow checkpoint files and configuration

```bash
# Example for ELECTRA-Base
mkdir -p $DATA_DIR/models
wget https://storage.googleapis.com/electra-data/electra_base.zip
unzip electra_base.zip -d $DATA_DIR/models/
```

Sources: [README.md:15-25]()

## ELECTRA Workflow Overview

The following diagram illustrates the end-to-end workflow for ELECTRA:

```mermaid
flowchart TD
    A["Raw Text"] -->|"build_pretraining_dataset.py"| B["TFRecord Files"]
    B -->|"run_pretraining.py"| C["Pre-trained ELECTRA Model"]
    C -->|"run_finetuning.py"| D["Fine-tuned Models"]
    
    subgraph "Configuration Files"
        E["configure_pretraining.py"]
        F["configure_finetuning.py"]
    end
    
    E -->|"config for"| B
    E -->|"config for"| C
    F -->|"config for"| D
    
    D --> G1["Classification Tasks"]
    D --> G2["Question Answering"]
    D --> G3["Sequence Tagging"]
```

Sources: [README.md:38-48](), [README.md:62-72](), [README.md:92-97]()

## Building a Pre-training Dataset

To create a pre-training dataset, you need raw text files and a vocabulary file:

1. Place a vocabulary file in `$DATA_DIR/vocab.txt` (you can use BERT's vocabulary)
2. Use the `build_pretraining_dataset.py` script to convert raw text to TFRecord format:

```bash
python build_pretraining_dataset.py \
  --corpus-dir=$DATA_DIR/raw_text \
  --vocab-file=$DATA_DIR/vocab.txt \
  --output-dir=$DATA_DIR/pretrain_tfrecords \
  --max-seq-length=128 \
  --num-processes=1
```

### Using OpenWebText Corpus

For a quick start with public data, the repository supports the OpenWebText corpus:

1. Download and extract OpenWebText to `$DATA_DIR/openwebtext`
2. Run the specialized script for processing this corpus:

```bash
python build_openwebtext_pretraining_dataset.py --data-dir $DATA_DIR --num-processes 5
```

Sources: [README.md:38-47](), [README.md:62-69]()

## Pre-training an ELECTRA Model

The following diagram shows the generator-discriminator architecture of ELECTRA:

```mermaid
flowchart LR
    Input["Input Sequence"] -->|"Mask some tokens"| Masked["Masked Sequence"]
    
    Masked --> Generator["Generator Model"]
    Generator -->|"Predict masked tokens"| Generated["Generated Tokens"]
    
    Input -->|"Original tokens"| Replaced["Partially Replaced Sequence"]
    Generated -->|"Replace masked positions"| Replaced
    
    Replaced --> Discriminator["Discriminator Model"]
    Discriminator -->|"Predict which tokens are replaced"| Output["Token Classifications"]
```

To pre-train an ELECTRA model:

```bash
python run_pretraining.py \
  --data-dir $DATA_DIR \
  --model-name electra_small_owt
```

This trains a small ELECTRA model on the OpenWebText data. The model weights will be saved in `$DATA_DIR/models/electra_small_owt`.

### Common Pre-training Options

Customize pre-training by adding hyperparameters:

```bash
python run_pretraining.py \
  --data-dir $DATA_DIR \
  --model-name my_electra_model \
  --hparams '{"model_size": "small", "learning_rate": 5e-4, "train_batch_size": 128}'
```

Some useful options include:
- `"debug": true` - Runs a tiny model for a few steps (for testing)
- `"model_size"` - One of "small", "base", or "large"
- `"num_train_steps"` - Controls pre-training duration
- `"learning_rate"` - Sets the learning rate
- `"train_batch_size"` - Sets the batch size

Sources: [README.md:48-85]()

## Fine-tuning ELECTRA on Downstream Tasks

The following diagram shows the ELECTRA fine-tuning system architecture:

```mermaid
flowchart TD
    A["Pre-trained ELECTRA Model"] --> B["run_finetuning.py"]
    B --> C["Task Implementations"]
    
    subgraph "Tasks"
        D["ClassificationTask"]
        E["QATask"]
        F["TaggingTask"]
    end
    
    C --> D & E & F
    
    G["configure_finetuning.py"] -->|"FinetuningConfig"| B
    
    D --> D1["GLUE Tasks (MNLI, SST, etc.)"]
    E --> E1["Question Answering (SQuAD, etc.)"]
    F --> F1["Sequence Tagging (Chunking)"]
```

### Fine-tuning on GLUE Tasks

To fine-tune on GLUE tasks:

1. Download the GLUE data using [this script](https://gist.github.com/W4ngatang/60c2bdb54d156a41194446737ce03e2e)
2. Set up the data in `$DATA_DIR/finetuning_data/`
3. Run fine-tuning:

```bash
python run_finetuning.py \
  --data-dir $DATA_DIR \
  --model-name electra_base \
  --hparams '{"model_size": "base", "task_names": ["mnli"]}'
```

### Fine-tuning for Question Answering

For SQuAD and other QA tasks:

1. Download the datasets and place them in `$DATA_DIR/finetuning_data/squad/`
2. Run fine-tuning:

```bash
python run_finetuning.py \
  --data-dir $DATA_DIR \
  --model-name electra_base \
  --hparams '{"model_size": "base", "task_names": ["squad"]}'
```

### Fine-tuning for Sequence Tagging

For tasks like chunking:

```bash
python run_finetuning.py \
  --data-dir $DATA_DIR \
  --model-name electra_base \
  --hparams '{"model_size": "base", "task_names": ["chunk"]}'
```

Sources: [README.md:92-140]()

## Data Directory Structure

The following diagram shows the expected directory structure for ELECTRA:

```mermaid
flowchart TD
    DataDir["$DATA_DIR"] --> Vocab["vocab.txt"]
    DataDir --> PretrainData["pretrain_tfrecords/"]
    PretrainData --> TFRecords["pretrain_data.tfrecord-*"]
    
    DataDir --> Models["models/"]
    Models --> ModelDirs["electra_small/
                         electra_base/
                         electra_large/"]
    
    DataDir --> FineTuningData["finetuning_data/"]
    FineTuningData --> Tasks["mnli/
                             squad/
                             cola/
                             etc."]
    
    ModelDirs --> Checkpoints["checkpoint
                              model.ckpt.*"]
    ModelDirs --> Results["results/"]
    ModelDirs --> FineTunedModels["finetuning_models/"]
```

Sources: [README.md:94-96]()

## Common Commands and Workflows

### Evaluating a Pre-trained Model

```bash
python run_pretraining.py \
  --data-dir $DATA_DIR \
  --model-name electra_small_owt \
  --hparams '{"do_train": false, "do_eval": true}'
```

### Evaluating a Fine-tuned Model

```bash
python run_finetuning.py \
  --data-dir $DATA_DIR \
  --model-name electra_base \
  --hparams '{
    "model_size": "base", 
    "task_names": ["mnli"], 
    "do_train": false, 
    "do_eval": true, 
    "init_checkpoint": "$DATA_DIR/models/electra_base/finetuning_models/mnli_model_1"
  }'
```

### Continuing Pre-training from a Checkpoint

```bash
python run_pretraining.py \
  --data-dir $DATA_DIR \
  --model-name electra_small \
  --hparams '{
    "num_train_steps": 4010000,
    "learning_rate": 2e-4,
    "generator_hidden_size": 1.0
  }'
```

Sources: [README.md:89-90](), [README.md:98-105](), [README.md:56-60]()

## Training Electric Instead of ELECTRA

To train an Electric model (which uses energy-based cloze models), use:

```bash
python run_pretraining.py \
  --data-dir $DATA_DIR \
  --model-name electric_model \
  --hparams '{
    "electra_objective": false,
    "electric_objective": true
  }'
```

Sources: [README.md:168-169]()

## Expected Performance

The following table shows expected performance for different ELECTRA model sizes:

| Model | CoLA | SST | MRPC | STS | QQP | MNLI | QNLI | RTE | SQuAD 1.1 | SQuAD 2.0 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ELECTRA-Large | 69.1 | 96.9 | 90.8 | 92.6 | 92.4 | 90.9 | 95.0 | 88.0 | 89.7 | 88.1 |
| ELECTRA-Base | 67.7 | 95.1 | 89.5 | 91.2 | 91.5 | 88.8 | 93.2 | 82.7 | 86.8 | 80.5 |
| ELECTRA-Small | 57.0 | 91.2 | 88.0 | 87.5 | 89.0 | 81.3 | 88.4 | 66.7 | 75.8 | 70.1 |

Note that fine-tuning performance can vary significantly between runs due to random initialization.

Sources: [README.md:153-164]()

---

# Page: Pre-training Pipeline

# Pre-training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [build_pretraining_dataset.py](build_pretraining_dataset.py)
- [run_pretraining.py](run_pretraining.py)

</details>



This document describes the end-to-end pipeline for pre-training ELECTRA models in the repository. It covers the process from raw text preparation to model training using the generator-discriminator framework that defines ELECTRA. For information about fine-tuning pre-trained models on downstream tasks, see [Fine-tuning Pipeline](#3).

## Overview of the Pre-training Pipeline

The ELECTRA pre-training pipeline consists of two main stages:

1. **Data Processing**: Converting raw text into TFRecord format suitable for efficient training
2. **Model Training**: Pre-training the ELECTRA model using the generator-discriminator approach

The pipeline implements the novel Replaced Token Detection (RTD) approach where a small generator network creates plausible replacements for masked tokens, and a discriminator network learns to distinguish between original and replaced tokens.

### Pipeline Workflow

```mermaid
flowchart TD
    A["Raw Text Files"] -->|"build_pretraining_dataset.py"| B["TFRecord Files"]
    C["OpenWebText Corpus"] -->|"build_openwebtext_pretraining_dataset.py"| B
    B -->|"run_pretraining.py"| D["Pre-trained ELECTRA Model"]
    
    E["configure_pretraining.py"] --> B
    E --> D
    
    subgraph "Data Processing Phase"
        A
        C
        B
        E
    end
    
    subgraph "Model Training Phase"
        D
    end
```

Sources: [build_pretraining_dataset.py:16-17](), [run_pretraining.py:16-17]()

## Data Processing

The first stage of the pipeline converts raw text into a format suitable for efficient pre-training. This involves tokenizing the text, creating masked language model examples, and storing them in TFRecord files.

### Data Processing Architecture

```mermaid
flowchart TD
    A["Raw Text Files"] --> B["ExampleBuilder"]
    B --> C["ExampleWriter"]
    C --> D["TFRecord Files"]
    
    E["FullTokenizer"] --> B
    
    F["configure_pretraining.PretrainingConfig"] --> G["build_pretraining_dataset.py"]
    G --> H["write_examples()"]
    H --> I["multiprocessing.Process"]
    I --> C
    
    subgraph "Raw Text Processing"
        J["Tokenize Text"]
        K["Create Text Segments"]
        L["Apply Masking"]
        M["Build Training Examples"]
    end
    
    B --> J --> K --> L --> M
```

Sources: [build_pretraining_dataset.py:34-114](), [build_pretraining_dataset.py:117-157]()

### Example Building

The `ExampleBuilder` class takes tokenized text and creates pre-training examples by:

1. Processing text line by line and accumulating tokens until reaching target length
2. Splitting accumulated tokens into first and second segments (similar to BERT's next sentence prediction)
3. Adding special tokens (`[CLS]`, `[SEP]`) and creating attention masks
4. Converting to TensorFlow examples with input IDs, input masks, and segment IDs

Key parameters that control example building:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `max_seq_length` | Number of tokens per example | 128 |
| `do_lower_case` | Whether to lowercase input text | True |
| `blanks_separate_docs` | Whether blank lines mark document boundaries | True |
| `strip_accents` | Whether to strip accents from characters | True |

Sources: [build_pretraining_dataset.py:34-114]()

### Parallel Processing

To efficiently process large text corpora, the pipeline supports parallel processing:

1. The input corpus directory is scanned for text files
2. Files are distributed among multiple processes
3. Each process runs the `write_examples` function independently
4. Examples are written to TFRecord shards

```mermaid
flowchart TD
    A["Raw Text Files"] --> B["File Distribution"]
    
    B --> C["Process 0"]
    B --> D["Process 1"]
    B --> E["Process N"]
    
    C --> F["TFRecord Shard 0"]
    D --> G["TFRecord Shard 1"]
    E --> H["TFRecord Shard N"]
    
    I["Command Line Arguments"] --> J["build_pretraining_dataset.main()"]
    J --> K["num_processes Parameter"]
    K --> B
```

Sources: [build_pretraining_dataset.py:160-194](), [build_pretraining_dataset.py:231-240]()

## Pre-training Configuration

The pre-training process is controlled by the `PretrainingConfig` class, which defines hyperparameters and settings for both data processing and model training.

### Configuration Parameters

Key configuration parameters include:

| Category | Parameters | Description |
|----------|------------|-------------|
| Model Architecture | `model_size`, `model_hparam_overrides` | Control transformer size and structure |
| Training Objective | `electra_objective`, `electric_objective` | Define training approach (ELECTRA, Electric, or MLM) |
| Generator Settings | `generator_hidden_size`, `generator_layers` | Control size of generator network |
| Training Parameters | `learning_rate`, `num_train_steps`, `train_batch_size` | Control training process |
| Data Settings | `pretrain_tfrecords`, `vocab_file`, `vocab_size` | Define input data sources |
| Hardware Settings | `use_tpu`, `num_tpu_cores` | Configure hardware acceleration |

Sources: [run_pretraining.py:40-43]()

### Configuration System

```mermaid
flowchart TD
    A["Command Line Arguments"] --> B["run_pretraining.main()"]
    B --> C["configure_pretraining.PretrainingConfig"]
    
    D["--data-dir"] --> C
    E["--model-name"] --> C
    F["--hparams JSON"] --> C
    
    C --> G["Model Hyperparameters"]
    C --> H["Data Paths"]
    C --> I["Training Settings"]
    
    G --> J["PretrainingModel"]
    H --> K["pretrain_data.get_input_fn()"]
    I --> L["optimization.create_optimizer()"]
    
    J --> M["Model Training"]
    K --> M
    L --> M
```

Sources: [run_pretraining.py:450-465]()

## ELECTRA Pre-training Process

The ELECTRA pre-training process implements a generator-discriminator framework where:

1. The generator learns to replace masked tokens
2. The discriminator learns to identify original vs. replaced tokens

### Generator-Discriminator Architecture

```mermaid
flowchart TD
    A["Masked Input"] --> B["Generator"]
    B --> C["Token Replacements"]
    C --> D["Fake Input"]
    D --> E["Discriminator"]
    
    F["PretrainingModel"] --> G["Generator Model"]
    F --> H["Discriminator Model"]
    
    G --> B
    H --> E
    
    I["MLM Loss"] --> G
    J["RTD Loss"] --> H
    
    K["Original Input"] --> L["Comparison"]
    D --> L
    L --> M["Is-Replaced Labels"]
    M --> E
    
    N["unmasked_inputs"] --> O["pretrain_helpers.mask()"]
    O --> A
```

Sources: [run_pretraining.py:37-163]()

### Token Masking and Replacement

The token masking and replacement process involves:

1. Masking tokens in the input (similar to BERT)
2. Generating replacements for masked tokens using the generator
3. Creating "fake" examples by replacing masked tokens with generator predictions
4. Training the discriminator to classify each token as "original" or "replaced"

```mermaid
sequenceDiagram
    participant O as Original Input
    participant M as Masked Input
    participant G as Generator
    participant F as Fake Input
    participant D as Discriminator
    
    O->>M: Apply Masking (mask_prob)
    M->>G: Feed masked tokens
    G->>F: Replace masked tokens
    F->>D: Feed with token-level labels
    Note over D: Learn to classify<br/>original vs. replaced
```

Sources: [run_pretraining.py:220-241]()

### Model Variants and Objectives

The pre-training pipeline supports multiple training objectives:

| Objective | Description | Configuration |
|-----------|-------------|---------------|
| ELECTRA | Generator creates replacements, discriminator identifies them | `"electra_objective": true` |
| Electric | Energy-based variant of ELECTRA | `"electric_objective": true` |
| MLM (BERT) | Standard masked language modeling | Both objectives set to false |

It also supports different generator configurations:

| Generator Type | Description | Configuration |
|----------------|-------------|---------------|
| Small Generator | Smaller than discriminator | `"generator_hidden_size"` < 1.0 |
| Shared Generator | Same size as discriminator | `"untied_generator": false` |
| Two-Tower | Bidirectional generator | `"two_tower_generator": true` |

Sources: [run_pretraining.py:56-93]()

## Running Pre-training

The pre-training pipeline can be run using the `run_pretraining.py` script with appropriate arguments:

```
python3 run_pretraining.py --data-dir DATA_DIR --model-name MODEL_NAME [--hparams HPARAMS]
```

Where:
- `DATA_DIR`: Directory containing pre-training data and where model weights will be saved
- `MODEL_NAME`: Name for the model being trained
- `HPARAMS`: JSON string or path to JSON file with hyperparameters

### Training Workflow

```mermaid
flowchart TD
    A["run_pretraining.py"] --> B["train_or_eval()"]
    B --> C["model_fn_builder()"]
    C --> D["TPUEstimator"]
    
    E["pretrain_data.get_input_fn()"] --> D
    
    D --> F["PretrainingModel"]
    F --> G["Generator & Discriminator"]
    
    H["optimization.create_optimizer()"] --> I["Training Loop"]
    I --> J["Save Checkpoints"]
    
    K["Evaluation Metrics"] --> L["Masked LM Accuracy"]
    K --> M["Discriminator Accuracy"]
    K --> N["Discriminator AUC"]
```

Sources: [run_pretraining.py:392-436]()

### Training Models of Different Sizes

The pre-training pipeline supports multiple model sizes through configuration parameters:

| Model Size | Hidden Size | Layers | Parameters | Configuration |
|------------|-------------|--------|------------|---------------|
| Small | 256 | 12 | 14M | `"model_size": "small"` |
| Base | 768 | 12 | 110M | `"model_size": "base"` |
| Large | 1024 | 24 | 335M | `"model_size": "large"` |

Example command for pre-training a small model:

```
python3 run_pretraining.py --data-dir $DATA_DIR --model-name electra_small_owt --hparams '{"model_size": "small"}'
```

For debugging or quick experimentation, you can use:

```
python3 run_pretraining.py --data-dir $DATA_DIR --model-name debug --hparams '{"debug": true}'
```

Sources: [README.md:70-85]()

## Performance Monitoring and Evaluation

During pre-training, the pipeline tracks various metrics:

| Metric | Description |
|--------|-------------|
| `masked_lm_accuracy` | Accuracy of the generator on masked tokens |
| `sampled_masked_lm_accuracy` | Accuracy of sampled tokens on masked positions |
| `disc_accuracy` | Accuracy of the discriminator |
| `disc_auc` | Area under ROC curve for discriminator predictions |
| `disc_precision` | Precision of discriminator |
| `disc_recall` | Recall of discriminator |

You can evaluate a pre-trained model without further training using:

```
python3 run_pretraining.py --data-dir $DATA_DIR --model-name MODEL_NAME --hparams '{"do_train": false, "do_eval": true}'
```

This will compute and output the evaluation metrics for the model.

Sources: [run_pretraining.py:131-162](), [run_pretraining.py:429-436]()

---

# Page: Data Preparation

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_openwebtext_pretraining_dataset.py](build_openwebtext_pretraining_dataset.py)
- [build_pretraining_dataset.py](build_pretraining_dataset.py)

</details>



This document explains how ELECTRA processes raw text data into TFRecord format suitable for pre-training. The data preparation process is a critical first step in the ELECTRA pre-training pipeline, where raw text is tokenized, segmented, and formatted into training examples that the model can consume efficiently.

For information about the pre-training configuration, see [Pre-training Configuration](#2.2). For details on the actual pre-training process, see [The Pre-training Process](#2.3).

## Overview of Data Preparation

The ELECTRA data preparation process transforms raw text files into TFRecord files containing tokenized, segmented examples ready for pre-training. The system supports both general text corpora and specialized handling for the OpenWebText corpus.

```mermaid
flowchart TD
    A["Raw Text Files"] --> B["Tokenization & Segmentation"]
    B --> C["Example Creation"]
    C --> D["TFRecord Format Conversion"]
    D --> E["Distributed TFRecord Files"]
    
    F["OpenWebText Corpus (TAR files)"] --> G["Extract Text Files"]
    G --> B
    
    subgraph "ExampleBuilder"
        B
        C
    end
    
    subgraph "ExampleWriter"
        D
        E
    end
    
    H["Vocab File"] --> B
```

Sources: [build_pretraining_dataset.py:16-158](), [build_openwebtext_pretraining_dataset.py:16-72]()

## Core Components

The data preparation system consists of two main components:

1. **ExampleBuilder**: Converts raw text into structured examples with proper tokenization and segmentation
2. **ExampleWriter**: Writes these examples to TFRecord files distributed across multiple output files

### ExampleBuilder

The `ExampleBuilder` class processes streams of text line by line, collecting text until it reaches a target length, then creating pre-training examples by:

1. Tokenizing the text using BERT's tokenizer
2. Segmenting the text into two segments (to enable next sentence prediction training)
3. Adding special tokens ([CLS], [SEP]) and padding

```mermaid
flowchart TD
    A["Input Text"] --> B["Tokenize Line"]
    B --> C["Add Tokens to Current Buffer"]
    C --> D{"Reached\nTarget Length?"}
    D -- "Yes" --> E["Create Example"]
    D -- "No" --> F["Continue Processing"]
    E --> G["Reset Buffer"]
    G --> F
    
    subgraph "Example Creation"
        H["Split into Two Segments"]
        I["Add Special Tokens ([CLS], [SEP])"]
        J["Add Padding"]
        K["Create TF Example"]
        
        H --> I --> J --> K
    end
    
    E --> H
```

Sources: [build_pretraining_dataset.py:34-114]()

### ExampleWriter

The `ExampleWriter` class handles the creation of TFRecord files from the examples generated by the `ExampleBuilder`. It manages:

1. Distributing examples across multiple output files
2. Parallel processing to handle large datasets efficiently
3. Progress tracking and reporting

The combination of these components enables the efficient transformation of large text corpora into a format suitable for ELECTRA pre-training.

Sources: [build_pretraining_dataset.py:117-157]()

## Detailed Process Flow

### Text Segmentation Strategy

The ELECTRA data preparation process uses a specific strategy for creating the two segments needed for pre-training:

1. Each example consists of two segments with special tokens: `[CLS] segment_1 [SEP] segment_2 [SEP]`
2. There's a 10% chance that an example will only have one segment, mimicking classification tasks
3. The target length for the first segment is typically half of the maximum sequence length
4. Lines are added to the first segment until it reaches its target length
5. Remaining lines go to the second segment
6. Both segments are trimmed to fit within the maximum sequence length

This approach creates diverse training examples that prepare the model for both single-sentence and sentence-pair tasks.

Sources: [build_pretraining_dataset.py:57-95]()

### Example Creation

When creating TF examples, the system:

1. Adds special tokens: `[CLS]` at the beginning, `[SEP]` between segments and at the end
2. Creates segment IDs (0 for the first segment, 1 for the second)
3. Creates an input mask (1 for real tokens, 0 for padding)
4. Pads all sequences to the maximum length

```mermaid
flowchart LR
    A["First Segment Text"] --> C
    B["Second Segment Text"] --> C
    
    subgraph "TF Example Creation"
        C["Add Special Tokens\n[CLS], [SEP]"]
        D["Create Segment IDs\n(0 for First, 1 for Second)"]
        E["Create Input Mask\n(1 for Real, 0 for Padding)"]
        F["Pad to Max Length"]
        G["Create TF Features"]
        
        C --> D --> E --> F --> G
    end
    
    G --> H["TF Example"]
```

The resulting TF Example contains three feature fields:
- `input_ids`: Token IDs including special tokens and padding
- `input_mask`: Mask identifying real tokens vs. padding
- `segment_ids`: Identifies which segment each token belongs to

Sources: [build_pretraining_dataset.py:97-114]()

## Parallel Processing

To efficiently process large text corpora, ELECTRA's data preparation system supports parallel processing across multiple CPU cores:

```mermaid
flowchart TD
    A["Input Corpus Directory"] --> B["Divide Files Among Processes"]
    
    B --> C["Process 0"]
    B --> D["Process 1"]
    B --> E["..."]
    B --> F["Process N"]
    
    C --> G["TFRecord Shard 0, N, 2N, ..."]
    D --> H["TFRecord Shard 1, N+1, 2N+1, ..."]
    E --> I["..."]
    F --> J["TFRecord Shard N-1, 2N-1, 3N-1, ..."]
    
    G & H & I & J --> K["Complete TFRecord Dataset"]
```

The parallel processing works by:
1. Dividing the input files evenly among the specified number of processes
2. Each process handles its subset of files independently
3. Each process writes to its own set of output TFRecord files
4. The result is a complete set of TFRecord files with examples evenly distributed

Sources: [build_pretraining_dataset.py:160-194](), [build_pretraining_dataset.py:231-240]()

## Special Handling for OpenWebText

The OpenWebText corpus requires special handling because it's distributed as TAR archives containing text files. The specialized script `build_openwebtext_pretraining_dataset.py` handles this by:

1. Extracting files from TAR archives to a temporary directory
2. Processing the extracted text files using the same `ExampleWriter` class
3. Cleaning up temporary files after processing

```mermaid
flowchart TD
    A["OpenWebText TAR Files"] --> B["Distribute TAR Files Among Processes"]
    
    B --> C["Process 0"]
    B --> D["Process 1"]
    B --> E["..."]
    
    subgraph "For Each Process"
        F["Extract TAR to Temp Directory"]
        G["Process Text Files with ExampleWriter"]
        H["Clean Up Temp Files"]
        
        F --> G --> H
    end
    
    C --> F
    D --> F
    E --> F
    
    G --> I["TFRecord Files"]
```

Sources: [build_openwebtext_pretraining_dataset.py:30-72]()

## Command-line Usage

### General Text Corpus Processing

To process a general text corpus, use `build_pretraining_dataset.py` with the following key parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--corpus-dir` | Directory containing text files | (Required) |
| `--vocab-file` | Path to BERT vocabulary file | (Required) |
| `--output-dir` | Directory to write TFRecord files | (Required) |
| `--max-seq-length` | Maximum sequence length | 128 |
| `--num-processes` | Number of parallel processes | 1 |
| `--blanks-separate-docs` | Whether blank lines indicate document boundaries | True |
| `--do-lower-case` | Whether to lowercase the text | True |
| `--do-strip-accents` | Whether to strip accents | True |

Example command:
```bash
python build_pretraining_dataset.py \
  --corpus-dir /path/to/corpus \
  --vocab-file /path/to/vocab.txt \
  --output-dir /path/to/output \
  --max-seq-length 128 \
  --num-processes 8
```

Sources: [build_pretraining_dataset.py:197-246]()

### OpenWebText Corpus Processing

To process the OpenWebText corpus, use `build_openwebtext_pretraining_dataset.py` with similar parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--data-dir` | Location of data (should contain 'openwebtext' subdir with TAR files) | (Required) |
| `--max-seq-length` | Maximum sequence length | 128 |
| `--num-processes` | Number of parallel processes | 1 |
| `--do-lower-case` | Whether to lowercase the text | True |
| `--do-strip-accents` | Whether to strip accents | True |

Example command:
```bash
python build_openwebtext_pretraining_dataset.py \
  --data-dir /path/to/data \
  --max-seq-length 128 \
  --num-processes 8
```

Sources: [build_openwebtext_pretraining_dataset.py:75-116]()

## Code Structure Map

To help navigate the codebase, here's a mapping of the key classes and functions involved in data preparation:

```mermaid
classDiagram
    class ExampleBuilder {
        +__init__(tokenizer, max_length)
        +add_line(line) TFExample?
        -_create_example()
        -_make_tf_example(first_segment, second_segment)
    }
    
    class ExampleWriter {
        +__init__(job_id, vocab_file, output_dir, max_seq_length, num_jobs, ...)
        +write_examples(input_file)
        +finish()
        +n_written
    }
    
    class write_examples {
        <<function>>
    }
    
    class main {
        <<function>>
    }
    
    ExampleWriter --> ExampleBuilder : uses
    write_examples --> ExampleWriter : creates
    main --> write_examples : calls
```

Sources: [build_pretraining_dataset.py:34-157](), [build_pretraining_dataset.py:160-246]()

## Key Takeaways

- The data preparation process transforms raw text into formatted TFRecord files suitable for ELECTRA pre-training
- The `ExampleBuilder` class handles tokenization and segmentation of text into appropriate training examples
- The `ExampleWriter` class manages writing these examples to distributed TFRecord files
- Parallel processing is supported to efficiently handle large text corpora
- Special handling is provided for the OpenWebText corpus through a dedicated script
- The resulting TFRecord files contain tokenized, segmented, and padded examples with appropriate features for pre-training

Once the data preparation is complete, the resulting TFRecord files can be used for pre-training ELECTRA models. For details on the pre-training process, see [The Pre-training Process](#2.3).

---

# Page: Building Pre-training Datasets

# Building Pre-training Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_pretraining_dataset.py](build_pretraining_dataset.py)

</details>



## Purpose and Scope
This document explains the data processing pipeline that converts raw text into TFRecord files suitable for pre-training ELECTRA models. It focuses on the functionality provided by the `build_pretraining_dataset.py` script, which is the first step in the ELECTRA pre-training pipeline.

For information about processing the OpenWebText corpus specifically, see [OpenWebText Dataset Processing](#2.1.2). For details on configuration options used during pre-training, see [Pre-training Configuration](#2.2).

## Data Pipeline Overview

The pre-training data pipeline transforms raw text documents into TFRecord files containing tokenized examples that ELECTRA can train on.

```mermaid
flowchart TD
    A["Raw Text Files"] --> B["Tokenization\n(FullTokenizer)"]
    B --> C["Example Building\n(ExampleBuilder)"]
    C --> D["TFRecord Writing\n(ExampleWriter)"]
    D --> E["TFRecord Files for Pre-training"]
    
    subgraph "build_pretraining_dataset.py"
        B
        C
        D
    end
```

Sources: [build_pretraining_dataset.py:16-244]()

The pipeline consists of these core components:

1. **Text Reading**: Raw text files are read from a specified corpus directory
2. **Tokenization**: Text is tokenized using a BERT WordPiece tokenizer 
3. **Example Building**: Tokens are assembled into training examples with special tokens and segmentation
4. **TFRecord Writing**: Examples are serialized and written to TFRecord files

## Example Builder

The `ExampleBuilder` class is responsible for converting streams of text into discrete examples for pre-training. It processes text line by line, accumulating tokens until it has enough to create a complete example.

```mermaid
flowchart TD
    A["Input Text Line"] --> B["Tokenize Line\n(add_line method)"]
    B --> C["Add to Current Buffer"]
    C --> D{"Buffer\nLength >= Target?"}
    D -->|"No"| E["Continue"]
    D -->|"Yes"| F["Create Example\n(_create_example)"]
    F --> G["Split into Segments"]
    G --> H["Format as TF Example\n(_make_tf_example)"]
    H --> I["Return Example"]
    E --> J["Read Next Line"]
    J --> A
    
    K["Empty Line"] --> L{"blanks_separate_docs\n= True?"}
    L -->|"Yes"| F
```

Sources: [build_pretraining_dataset.py:34-115]()

### Key Characteristics

1. **Document Boundaries**: Empty lines can optionally mark document boundaries, triggering the creation of a new example
2. **Segmentation**: Each example consists of either one or two "segments" of text:
   - 10% chance of creating a single-segment example (mimicking classification tasks)
   - 90% chance of creating a two-segment example (for next sentence prediction tasks)
3. **Variable Length**: 
   - 95% of examples use the maximum sequence length
   - 5% of examples use a random length between 5 and the maximum
4. **Segment Splitting**: When creating two segments, the algorithm tries to make them roughly equal in length

Sources: [build_pretraining_dataset.py:60-61](), [build_pretraining_dataset.py:90-93](), [build_pretraining_dataset.py:66-79]()

### Example Structure

Each generated example is a TensorFlow Example proto with three feature fields:

```mermaid
flowchart TD
    A["TF Example"] --> B["input_ids"]
    A --> C["input_mask"]
    A --> D["segment_ids"]
    
    B --> E["Token IDs including [CLS], [SEP]"]
    C --> F["Mask (1 for real tokens, 0 for padding)"]
    D --> G["Segment IDs (0 for first segment, 1 for second)"]
```

Sources: [build_pretraining_dataset.py:97-114]()

For a typical two-segment example with maximum sequence length of 128, the structure would be:

| Position | Tokens | Input Mask | Segment IDs |
|----------|--------|------------|-------------|
| 0 | [CLS] | 1 | 0 |
| 1-N | first_segment | 1 | 0 |
| N+1 | [SEP] | 1 | 0 |
| N+2-M | second_segment | 1 | 1 |
| M+1 | [SEP] | 1 | 1 |
| M+2-128 | padding | 0 | 0 |

The `_make_tf_example` method constructs this structure by:
1. Starting with `[CLS]` + first segment + `[SEP]`
2. Adding second segment + `[SEP]` if present
3. Adding appropriate segment IDs (0 for first segment, 1 for second)
4. Setting input mask (1 for real tokens, 0 for padding)
5. Padding all sequences to the maximum length

Sources: [build_pretraining_dataset.py:97-114]()

## Example Writer

The `ExampleWriter` class handles writing the generated examples to TFRecord files. It distributes examples across multiple output files for efficient processing and storage.

```mermaid
flowchart TD
    A["ExampleBuilder"] --> B["TF Example"]
    B --> C["ExampleWriter"]
    C --> D["Distribute Examples\n(Round-robin)"]
    D --> E["TFRecord File 0"]
    D --> F["TFRecord File 1"]
    D --> G["..."]
    D --> H["TFRecord File N-1"]
```

Sources: [build_pretraining_dataset.py:117-157]()

Output files follow the naming pattern `pretrain_data.tfrecord-{i}-of-{total}`, where:
- `i` is the file index (0-based)
- `total` is the total number of output files (default: 1000)

Each `ExampleWriter` instance is responsible for writing to a subset of the output files based on its job ID. The `write_examples` method reads an input file line by line, creating examples, and distributing them across the output files in a round-robin fashion.

Sources: [build_pretraining_dataset.py:133-134](), [build_pretraining_dataset.py:146-148]()

## Parallel Processing

The script supports parallel processing to handle large corpora efficiently. It distributes the workload across multiple processes, with each process handling a subset of the input files and writing to a subset of the output files.

```mermaid
flowchart TD
    A["Input Files"] --> B["Sort and Distribute\nby Process ID"]
    
    B --> C["Process 0"]
    B --> D["Process 1"]
    B --> E["..."]
    B --> F["Process N-1"]
    
    C --> G["Output TFRecord Files\n(subset based on job_id)"]
    D --> G
    E --> G
    F --> G
```

Sources: [build_pretraining_dataset.py:231-240]()

File distribution works as follows:
- Input files are sorted alphabetically
- Files are assigned to processes based on their index modulo the number of processes
- Files are processed in random order within each process to distribute the workload evenly
- Each process only writes to output files where `file_index % num_processes == process_id`

Each process reports progress periodically, showing:
- Number of files processed
- Percentage complete
- Elapsed time
- Estimated time remaining
- Number of examples written

Sources: [build_pretraining_dataset.py:180-181](), [build_pretraining_dataset.py:131-135](), [build_pretraining_dataset.py:182](), [build_pretraining_dataset.py:187-191]()

## Command-line Usage

The script is run as a command-line tool with these options:

| Option | Description | Default |
|--------|-------------|---------|
| `--corpus-dir` | Directory containing raw text files | (Required) |
| `--vocab-file` | BERT vocabulary file | (Required) |
| `--output-dir` | Directory for output TFRecord files | (Required) |
| `--max-seq-length` | Maximum number of tokens per example | 128 |
| `--num-processes` | Number of parallel processes | 1 |
| `--blanks-separate-docs` | Whether blank lines indicate document boundaries | True |
| `--do-lower-case` | Whether to lowercase input text | True |
| `--no-lower-case` | Whether to preserve case in input text | False |
| `--do-strip-accents` | Whether to strip accents from characters | True |
| `--no-strip-accents` | Whether to preserve accents in characters | False |

Sources: [build_pretraining_dataset.py:198-226]()

### Example Command

```bash
python build_pretraining_dataset.py \
  --corpus-dir=/path/to/corpus \
  --vocab-file=/path/to/vocab.txt \
  --output-dir=/path/to/output \
  --max-seq-length=128 \
  --num-processes=8
```

## Integration with Pre-training Pipeline

The TFRecord files generated by this script are used as input to the ELECTRA pre-training process. The `run_pretraining.py` script reads these files and uses them to train the generator and discriminator models.

```mermaid
flowchart LR
    A["Raw Text Files"] --> B["build_pretraining_dataset.py"]
    B --> C["TFRecord Files"]
    C --> D["run_pretraining.py"]
    D --> E["Pre-trained ELECTRA Model"]
    
    F["configure_pretraining.py"] --> B
    F --> D
```

The format of the TFRecord files is designed to be compatible with the input pipeline in `run_pretraining.py`, which expects examples with `input_ids`, `input_mask`, and `segment_ids` features. These features are used to construct masked inputs for the generator, which creates token replacements that the discriminator learns to identify.

---

# Page: OpenWebText Dataset Processing

# OpenWebText Dataset Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_openwebtext_pretraining_dataset.py](build_openwebtext_pretraining_dataset.py)

</details>



## Purpose and Scope

This document explains how the ELECTRA codebase processes the OpenWebText corpus for pre-training language models. It covers the specialized script designed to transform the raw OpenWebText corpus into TFRecord examples suitable for ELECTRA pre-training. For information about general pre-training data preparation, see [Building Pre-training Datasets](#2.1.1).

Sources: [build_openwebtext_pretraining_dataset.py:16-16]()

## OpenWebText Corpus Overview

OpenWebText is a large-scale text corpus created as an open recreation of the WebText dataset used to train models like GPT-2. It consists of text extracted from URLs shared on Reddit that received at least 3 karma. The corpus is distributed as a collection of tar files, each containing multiple text documents.

The ELECTRA repository includes specialized processing for this particular corpus due to its specific packaging format and large size.

## Processing Workflow

```mermaid
flowchart TD
    A["OpenWebText TAR Files"] -->|"Parallel Processing"| B["build_openwebtext_pretraining_dataset.py"]
    B -->|"Job Distribution"| C["Process 0"]
    B -->|"Job Distribution"| D["Process 1"]
    B -->|"Job Distribution"| E["Process N"]
    
    C --> F["ExampleWriter"]
    D --> F
    E --> F
    
    F -->|"write_examples()"| G["Extract TAR files"]
    G -->|"Process text files"| H["Tokenization/Segmentation"]
    H --> I["TFRecord Files"]
    
    J["Vocab File"] --> F
    K["Command Line Args"] --> B
```

**OpenWebText Processing Pipeline**

Sources: [build_openwebtext_pretraining_dataset.py:30-72](), [build_openwebtext_pretraining_dataset.py:75-113]()

The script follows these key steps:

1. Each process is assigned a subset of the tar files in the OpenWebText directory
2. For each tar file, the process:
   - Creates a temporary directory
   - Extracts the tar file contents
   - Processes each extracted text file
   - Converts text into examples using the `ExampleWriter`
   - Cleans up temporary files
3. Example creation includes tokenization, sequence segmentation, and writing to TFRecord format

Sources: [build_openwebtext_pretraining_dataset.py:51-71]()

## Integration with Pretraining Pipeline

```mermaid
flowchart LR
    A["OpenWebText Corpus"] -->|"build_openwebtext_pretraining_dataset.py"| B["TFRecord Files"]
    B --> C["Pretraining Data Input Pipeline"]
    C --> D["ELECTRA Pretraining"]
    
    E["build_pretraining_dataset.py"] --> F["ExampleWriter"]
    F --> B
    
    G["write_examples()"] --> H["extract TAR files"]
    H --> I["process text files"]
    I --> J["create examples"]
    J --> B
```

**Integration with ELECTRA Pretraining System**

Sources: [build_openwebtext_pretraining_dataset.py:40-49]()

The `build_openwebtext_pretraining_dataset.py` script leverages the `ExampleWriter` class from the general `build_pretraining_dataset` module, adapting it specifically for the OpenWebText corpus format. This ensures consistency in the output format regardless of the input corpus type.

## File Organization and Directory Structure

The script expects and creates the following directory structure:

| Directory/File | Purpose |
|----------------|---------|
| `<data_dir>/openwebtext/` | Source location for OpenWebText tar files |
| `<data_dir>/vocab.txt` | Vocabulary file for tokenization |
| `<data_dir>/tmp/job_<id>/` | Temporary directory for extracting tar files |
| `<data_dir>/pretrain_tfrecords/` | Output directory for TFRecord files |

Sources: [build_openwebtext_pretraining_dataset.py:32-33](), [build_openwebtext_pretraining_dataset.py:102]()

## Parallel Processing Architecture

The script implements a multi-processing approach to accelerate data preparation for large corpora like OpenWebText.

```mermaid
flowchart TD
    A["main()"] -->|"args.num_processes > 1"| B["Create Multiple Processes"]
    A -->|"args.num_processes = 1"| C["Single Process"]
    
    B --> D["Process 0"]
    B --> E["Process 1"]
    B --> F["..."]
    B --> G["Process N-1"]
    
    C -->|"write_examples(0, args)"| H["Process all files"]
    
    D -->|"write_examples(0, args)"| I["Process files where i % num_processes = 0"]
    E -->|"write_examples(1, args)"| J["Process files where i % num_processes = 1"]
    G -->|"write_examples(N-1, args)"| K["Process files where i % num_processes = N-1"]
    
    I --> L["TFRecord Shards"]
    J --> L
    K --> L
    H --> L
```

**Parallel Processing Architecture**

Sources: [build_openwebtext_pretraining_dataset.py:103-112]()

Each process:
1. Is assigned a job ID from 0 to `num_processes-1`
2. Processes only tar files where the index modulo `num_processes` equals its job ID
3. Creates its own `ExampleWriter` instance
4. Writes examples to its assigned TFRecord shards

This approach enables efficient parallel processing without file access conflicts.

## Command-Line Options

The script provides several command-line arguments to customize processing:

| Argument | Default | Description |
|----------|---------|-------------|
| `--data-dir` | (Required) | Location of data (vocab file, corpus, etc.) |
| `--max-seq-length` | 128 | Maximum number of tokens per example |
| `--num-processes` | 1 | Number of parallel processes to use |
| `--do-lower-case` / `--no-lower-case` | True | Whether to lowercase input text |
| `--do-strip-accents` / `--no-strip-accents` | True | Whether to strip accents from text |

Sources: [build_openwebtext_pretraining_dataset.py:76-98]()

## Text Processing Specifics

The OpenWebText processor handles text with these specific settings:

- Sets `blanks_separate_docs` to `False`, treating blank lines as part of the same document
- Processes each text file as a continuous stream of text
- Applies optional text normalization (lowercase, accent stripping)
- Uses the same tokenization and sequence length constraints as the general pre-training pipeline

Sources: [build_openwebtext_pretraining_dataset.py:40-49]()

## Usage Example

To process the OpenWebText corpus with 8 parallel processes and a maximum sequence length of 512:

```bash
python build_openwebtext_pretraining_dataset.py \
  --data-dir=/path/to/data \
  --max-seq-length=512 \
  --num-processes=8
```

This will create TFRecord files in `/path/to/data/pretrain_tfrecords/` that can be used for ELECTRA pre-training.

Sources: [build_openwebtext_pretraining_dataset.py:75-102]()

---

# Page: Pre-training Configuration

# Pre-training Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configure_pretraining.py](configure_pretraining.py)

</details>



This page documents the configuration system for pre-training ELECTRA models. The pre-training configuration controls model architecture, training process, optimization parameters, and data handling settings. For information about fine-tuning configuration, see [Fine-tuning Configuration](#3.1).

## Overview

The ELECTRA pre-training configuration is managed through the `PretrainingConfig` class defined in [configure_pretraining.py](). This class serves as a central repository for all hyperparameters and settings required during pre-training, providing sensible defaults while allowing customization through overrides.

```mermaid
classDiagram
    class PretrainingConfig {
        +String model_name
        +String data_dir
        +Boolean debug
        +Boolean do_train
        +Boolean do_eval
        +Boolean electra_objective
        +Boolean electric_objective
        +Float gen_weight
        +Float disc_weight
        +Float mask_prob
        +update(kwargs)
    }
```

Sources: [configure_pretraining.py:25-143]()

## Configuration Parameters

The configuration parameters are organized into logical groups that control different aspects of the pre-training process:

### Model Architecture Parameters

These parameters define the structure and size of the ELECTRA model:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `model_size` | "small" | Base model size: "small", "base", or "large" |
| `model_hparam_overrides` | {} | Override specific transformer hyperparameters |
| `embedding_size` | Size-dependent | Size of token embeddings (128 for small) |
| `vocab_size` | 30522 | Number of tokens in vocabulary |
| `max_seq_length` | 128 | Maximum sequence length for input tokens |
| `do_lower_case` | True | Whether to lowercase input text |

Sources: [configure_pretraining.py:56-66]()

### Loss Function Parameters

These parameters control the training objectives:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `electra_objective` | True | Whether to use ELECTRA's replaced token detection |
| `electric_objective` | False | Whether to use Electric's energy-based approach |
| `gen_weight` | 1.0 | Weight of generator loss in total loss |
| `disc_weight` | 50.0 | Weight of discriminator loss in total loss |
| `mask_prob` | 0.15 | Percentage of input tokens to mask out/replace |

Sources: [configure_pretraining.py:34-40]()

### Generator-Discriminator Parameters

These control the relationship between the generator and discriminator models:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `uniform_generator` | False | Use uniform random generator instead of learned |
| `two_tower_generator` | False | Use two-tower cloze model for generator |
| `untied_generator_embeddings` | False | Use separate embeddings for generator |
| `untied_generator` | True | Use separate weights for generator |
| `generator_layers` | 1.0 | Fraction of discriminator layers for generator |
| `generator_hidden_size` | 0.25 | Fraction of discriminator hidden size for generator |
| `disallow_correct` | False | Force generator to predict incorrect tokens |
| `temperature` | 1.0 | Temperature for sampling from generator |

Sources: [configure_pretraining.py:68-79]()

### Optimization Parameters

These control the training optimization process:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `learning_rate` | 5e-4 | Initial learning rate |
| `lr_decay_power` | 1.0 | Power for learning rate decay (1.0 = linear) |
| `weight_decay_rate` | 0.01 | Weight decay rate for L2 regularization |
| `num_warmup_steps` | 10000 | Steps for learning rate warmup |
| `num_train_steps` | 1000000 | Total number of training steps |

Sources: [configure_pretraining.py:42-46]()

### Training Control Parameters

These control the training process flow:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `do_train` | True | Whether to perform training |
| `do_eval` | False | Whether to evaluate on unlabeled data |
| `iterations_per_loop` | 200 | Steps per training loop |
| `save_checkpoints_steps` | 1000 | Steps between checkpoint saves |
| `keep_checkpoint_max` | 5 | Maximum number of recent checkpoints to keep |
| `train_batch_size` | 128 | Batch size during training |
| `eval_batch_size` | 128 | Batch size during evaluation |

Sources: [configure_pretraining.py:31-32](), [configure_pretraining.py:48-54](), [configure_pretraining.py:81-84]()

### TPU Parameters

These control TPU usage for distributed training:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `use_tpu` | False | Whether to use TPU for training |
| `num_tpu_cores` | 1 | Number of TPU cores to use |
| `tpu_job_name` | None | TPU job name |
| `tpu_name` | None | Name of the Cloud TPU |
| `tpu_zone` | None | GCE zone where the Cloud TPU is located |
| `gcp_project` | None | GCP project name |

Sources: [configure_pretraining.py:86-92]()

### Data Path Parameters

These specify where to find and store data:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `pretrain_tfrecords` | `<data_dir>/pretrain_tfrecords/pretrain_data.tfrecord*` | Path to pre-training TFRecords |
| `vocab_file` | `<data_dir>/vocab.txt` | Path to vocabulary file |
| `model_dir` | `<data_dir>/models/<model_name>` | Directory for model checkpoints |
| `results_txt` | `<model_dir>/results/unsup_results.txt` | Path for text results |
| `results_pkl` | `<model_dir>/results/unsup_results.pkl` | Path for pickle results |

Sources: [configure_pretraining.py:94-101]()

## Configuration Hierarchy

ELECTRA uses a hierarchical approach to parameter specification, allowing sensible defaults to be overridden in stages:

```mermaid
flowchart TD
    A["Default Values\n(in PretrainingConfig)"] --> B["Model Size Overrides\n(small/base/large)"]
    B --> C["Debug Mode Overrides\n(if debug=True)"]
    C --> D["User-Specified Overrides\n(from kwargs)"]
    D --> E["Final Configuration"]
```

Sources: [configure_pretraining.py:109-137]()

The order of precedence for parameter values is:
1. Default values hardcoded in `PretrainingConfig`
2. Model size-specific overrides based on `model_size`
3. Debug mode settings (if `debug=True`)
4. User-specified overrides provided via `kwargs`

## Integration with the Pre-training System

The configuration object is central to the pre-training process, influencing all components:

```mermaid
flowchart TD
    subgraph "run_pretraining.py"
        A["parse_args()"] --> B["PretrainingConfig"]
        B --> C["build_model()"]
        B --> D["get_input_fn()"]
        B --> E["train_or_eval()"]
    end
    
    subgraph "Model Components"
        C --> F["PretrainingModel"]
        F --> G["Generator\n(modeling.BertModel)"]
        F --> H["Discriminator\n(modeling.BertModel)"]
    end
    
    subgraph "Data Pipeline"
        D --> I["pretrain_data.Inputs"]
        I --> J["TFRecord Files"]
    end
    
    subgraph "Training Loop"
        E --> K["Optimizer"]
        E --> L["Learning Rate Schedule"]
        E --> M["TPU Estimator"]
    end
```

Sources: [configure_pretraining.py](), [README.md:37-54](), [README.md:48-85]()

## Common Configuration Scenarios

### Pre-defined Model Sizes

ELECTRA comes with predefined configurations for different model sizes:

#### Small (14M parameters)
```json
{
  "model_size": "small",
  "embedding_size": 128
}
```

#### Base (110M parameters)
```json
{
  "model_size": "base",
  "embedding_size": 768,
  "generator_hidden_size": 0.33333,
  "learning_rate": 2e-4,
  "train_batch_size": 256,
  "max_seq_length": 512
}
```

#### Large (335M parameters)
```json
{
  "model_size": "large",
  "embedding_size": 1024,
  "generator_hidden_size": 0.33333,
  "learning_rate": 2e-4,
  "train_batch_size": 2048,
  "max_seq_length": 512,
  "mask_prob": 0.25
}
```

Sources: [README.md:17-27](), [configure_pretraining.py:118-132]()

### Training Objectives

ELECTRA supports multiple training objectives that can be specified in the configuration:

```mermaid
flowchart LR
    subgraph "Training Objectives"
        A["electra_objective: true\nelectric_objective: false"] --> B["ELECTRA\nReplaced Token Detection"]
        C["electra_objective: false\nelectric_objective: true"] --> D["Electric\nEnergy-Based Model"]
        E["electra_objective: false\nelectric_objective: false"] --> F["BERT-style\nMasked Language Modeling"]
    end
```

Sources: [configure_pretraining.py:34-37](), [README.md:76-78]()

### Debug Mode

For quick testing and debugging, ELECTRA provides a debug mode with reduced parameter values:

```json
{
  "debug": true,
  "train_batch_size": 8,
  "num_train_steps": 20,
  "eval_batch_size": 4,
  "iterations_per_loop": 1,
  "num_eval_steps": 2
}
```

Sources: [configure_pretraining.py:109-115]()

## Using the Configuration System

### Via Command Line

The configuration is typically specified when running the pre-training script:

```bash
python3 run_pretraining.py --data-dir $DATA_DIR --model-name electra_small --hparams '{"learning_rate": 3e-4, "train_batch_size": 64}'
```

The `--hparams` argument accepts either a JSON string or a path to a JSON file.

Sources: [README.md:74-82]()

### In Code

Within the codebase, the configuration object is initialized and used:

```python
config = PretrainingConfig(
    model_name="electra_small",
    data_dir="/path/to/data",
    learning_rate=3e-4
)
```

The configuration can be updated after creation using the `update` method:

```python
config.update({"train_batch_size": 64, "num_train_steps": 500000})
```

Sources: [configure_pretraining.py:25-29](), [configure_pretraining.py:139-143]()

## Parameter Validation and Defaults

The configuration system validates that all provided parameters are recognized. If an unknown parameter is provided, an error is raised:

```python
def update(self, kwargs):
    for k, v in kwargs.items():
        if k not in self.__dict__:
            raise ValueError("Unknown hparam " + k)
        self.__dict__[k] = v
```

The system also enforces dependencies between parameters. For example, when using the Electric objective, the `two_tower_generator` parameter is automatically set to `True`:

```python
if self.electric_objective:
    self.two_tower_generator = True  # electric requires a two-tower generator
```

Sources: [configure_pretraining.py:139-143](), [configure_pretraining.py:133-134]()

## Examples

### Training ELECTRA-Small on OpenWebText

```bash
python3 run_pretraining.py --data-dir $DATA_DIR --model-name electra_small_owt
```

### Training with Electric Objective

```bash
python3 run_pretraining.py --data-dir $DATA_DIR --model-name electric_model --hparams '{"electra_objective": false, "electric_objective": true}'
```

### Debug Mode with Custom Learning Rate

```bash
python3 run_pretraining.py --data-dir $DATA_DIR --model-name debug_test --hparams '{"debug": true, "learning_rate": 1e-4}'
```

Sources: [README.md:70-72](), [README.md:166-168]()

---

# Page: The Pre-training Process

# The Pre-training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run_pretraining.py](run_pretraining.py)

</details>



This document describes the pre-training process for ELECTRA (Efficiently Learning an Encoder that Classifies Token Replacements Accurately). It covers the implementation details of how ELECTRA models are pre-trained using the generator-discriminator framework in the codebase. For information about preparing data for pre-training, see [Data Preparation](#2.1). For configuration options, see [Pre-training Configuration](#2.2).

## Overview of the Pre-training Process

ELECTRA employs a novel pre-training approach called replaced token detection. Unlike masked language modeling (MLM) used in BERT, which only learns from 15% of tokens that are masked, ELECTRA learns from all input tokens by training a discriminator to determine whether each token is original or has been replaced by a generator.

The pre-training process consists of the following key steps:
1. Masking tokens in the input text
2. Using a generator to predict replacements for masked tokens
3. Creating "fake" data by replacing masked tokens with generator predictions
4. Training a discriminator to classify which tokens are original vs. replaced
5. Jointly optimizing both generator and discriminator models

Sources: [run_pretraining.py:16-39]()

## Generator-Discriminator Architecture

The core of ELECTRA's pre-training process is the generator-discriminator framework implemented in the `PretrainingModel` class.

```mermaid
flowchart TD
    A["Input Text"] -->|"Mask 15% of Tokens"| B["Masked Input"]
    B --> C["Generator"]
    C -->|"Token Predictions"| D["Sample Replacements"]
    D --> E["Corrupted Input"]
    E --> F["Discriminator"]
    F -->|"Real/Fake Classifications"| G["Loss Calculation"]
    G --> H["Model Updates"]
    H --> C
    H --> F
    
    subgraph "PretrainingModel"
        B
        C
        D
        E
        F
        G
    end
    
    I["Masked LM Loss"] --> G
    J["Discriminator Loss"] --> G
```

The generator can be configured in several ways:
- Full-sized model (same as discriminator)
- Smaller model with fewer parameters
- Tied or untied parameters with the discriminator
- Two-tower cloze model (for electric objective)
- Uniform sampling (baseline)

Sources: [run_pretraining.py:37-163](), [run_pretraining.py:318-348]()

## Masking and Token Replacement Process

During pre-training, the system first creates masked inputs, then generates replacements for those masked tokens to create the training signal for the discriminator.

```mermaid
flowchart LR
    A["Original Input"] -->|"mask()"| B["Masked Input"]
    B --> C["Generator Model"]
    C -->|"_get_masked_lm_output()"| D["Softmax Predictions"]
    D -->|"_get_fake_data()"| E["Token Replacements"]
    E --> F["Corrupted Input"]
    F --> G["Discriminator Model"]
    G -->|"_get_discriminator_output()"| H["Binary Classifications"]
    
    subgraph "Token Replacement Steps"
        I["1. Sample tokens from generator logits"]
        J["2. Replace masked positions with samples"]
        K["3. Label replaced tokens as fake"]
        L["4. Create binary classification labels"]
    end
```

Key functions in this process:
- `mask()`: Creates masked inputs by replacing tokens with [MASK]
- `_get_masked_lm_output()`: Gets generator predictions for masked positions
- `_get_fake_data()`: Creates corrupted input with sampled tokens
- `_get_discriminator_output()`: Applies discriminator and calculates loss

Sources: [run_pretraining.py:52-54](), [run_pretraining.py:164-181](), [run_pretraining.py:220-241](), [run_pretraining.py:183-218]()

## Implementation Details

### PretrainingModel Class

The `PretrainingModel` class is the core implementation of ELECTRA pre-training. It initializes both the generator and discriminator networks and coordinates the training process between them.

Key components:
- **Constructor**: Sets up the model architecture based on configuration
- **Generator creation**: Different options based on configuration settings
- **Discriminator creation**: Uses the same architecture as BERT
- **Fake data creation**: Creates corrupt inputs for discriminator training
- **Loss calculation**: Combines generator and discriminator losses

Sources: [run_pretraining.py:37-163]()

### Generator Options

The system supports multiple generator configurations, allowing flexibility in the pre-training approach:

| Generator Type | Description | Configuration Settings |
|----------------|-------------|------------------------|
| Uniform Generator | Simple baseline that samples tokens uniformly | `uniform_generator=True` |
| Small Generator | Smaller transformer with fewer parameters | `untied_generator=True` |
| Full-size Generator | Same architecture as discriminator | `untied_generator=False` |
| Two-tower Generator | Used for "electric" objective | `two_tower_generator=True` |

The most common configuration is a smaller generator (typically 1/3 - 1/4 the size of the discriminator) with untied weights, which provides a good balance between performance and efficiency.

Sources: [run_pretraining.py:56-96](), [run_pretraining.py:338-348]()

### Token Masking and Replacement

The token replacement process follows these steps:

1. **Mask input tokens**: Replace 15% of tokens with [MASK] using `mask()` function
2. **Generate replacements**: Use generator to predict replacements for masked positions
3. **Sample from generator**: Sample token IDs from generator's softmax output
4. **Create corrupted input**: Replace masked tokens with sampled tokens
5. **Create binary labels**: Mark replaced tokens as fake (1) and original tokens as real (0)

When using the standard ELECTRA objective, tokens are only labeled as fake if they were both masked and replaced with a token different from the original.

Sources: [run_pretraining.py:52-54](), [run_pretraining.py:220-241]()

### Loss Calculation

The total loss for pre-training is a weighted combination of two components:

1. **Generator loss**: Masked language modeling loss for predicting masked tokens
2. **Discriminator loss**: Binary classification loss for detecting fake tokens

The weighting between these losses is controlled by `gen_weight` and `disc_weight` configuration parameters.

```
total_loss = gen_weight * generator_loss + disc_weight * discriminator_loss
```

Sources: [run_pretraining.py:96-108]()

## Training and Evaluation Workflow

The pre-training process is executed through the `train_or_eval` function, which handles the setup of TPU estimators and input functions.

```mermaid
flowchart TD
    A["configure_pretraining.py"] -->|"PretrainingConfig"| B["train_or_eval()"]
    B --> C["model_fn_builder()"]
    C --> D["TPUEstimator"]
    E["pretrain_data.get_input_fn()"] --> D
    
    D -->|"do_train=True"| F["estimator.train()"]
    D -->|"do_eval=True"| G["estimator.evaluate()"]
    
    F --> H["PretrainingModel"]
    G --> H
    
    H --> I["optimization.create_optimizer()"]
    I --> J["Model Training"]
    
    K["TPUConfig"] --> D
    L["RunConfig"] --> D
```

The training pipeline involves:
1. Setting up TPU configuration (if using TPUs)
2. Creating a model function using `model_fn_builder()`
3. Initializing a `TPUEstimator` with the model function
4. Calling `estimator.train()` with the input function from `pretrain_data`

Sources: [run_pretraining.py:392-437](), [run_pretraining.py:351-389]()

## Evaluation Metrics

During pre-training, several metrics are tracked to monitor progress:

| Metric | Description |
|--------|-------------|
| `masked_lm_accuracy` | Accuracy of generator's masked token predictions |
| `masked_lm_loss` | Loss value for the masked language modeling task |
| `sampled_masked_lm_accuracy` | Accuracy of tokens sampled from generator |
| `disc_loss` | Loss value for the discriminator's classification task |
| `disc_auc` | Area under the ROC curve for discriminator predictions |
| `disc_accuracy` | Accuracy of discriminator's real/fake classifications |
| `disc_precision` | Precision of discriminator's fake token predictions |
| `disc_recall` | Recall of discriminator's fake token predictions |

These metrics are calculated in the `metric_fn` within the `PretrainingModel` class.

Sources: [run_pretraining.py:131-162]()

## Running Pre-training

Pre-training is typically initiated through the `main()` function, which parses command-line arguments and calls `train_or_eval()` with the appropriate configuration.

Required arguments:
- `--data-dir`: Directory containing pre-training data
- `--model-name`: Name of the model being trained
- `--hparams`: JSON dictionary of hyperparameters or path to JSON file

Example command:
```
python run_pretraining.py \
  --data-dir=data/ \
  --model-name=electra_base \
  --hparams='{"model_size": "base", "learning_rate": 5e-4}'
```

Sources: [run_pretraining.py:450-469]()

## Conclusion

The ELECTRA pre-training process implements a novel generator-discriminator approach that enables more efficient language representation learning compared to traditional masked language modeling. The implementation in this codebase provides flexibility in model configuration, supports distributed training on TPUs, and includes comprehensive evaluation metrics to monitor training progress.

For more detailed information about specific aspects of the pre-training process, see:
- [ELECTRA Pre-training Architecture](#2.3.1) for deeper technical details
- [Token Masking and Replacement](#2.3.2) for specifics on the token replacement mechanism

---

# Page: ELECTRA Pre-training Architecture

# ELECTRA Pre-training Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pretrain/pretrain_helpers.py](pretrain/pretrain_helpers.py)
- [run_pretraining.py](run_pretraining.py)

</details>



This document provides a detailed technical explanation of the ELECTRA pre-training architecture, focusing on the generator-discriminator framework that defines ELECTRA's approach to language representation learning. For information about token masking and replacement strategies, see [Token Masking and Replacement](#2.3.2). For the overall pre-training process, see [The Pre-training Process](#2.3).

## Architecture Overview

The ELECTRA (Efficiently Learning an Encoder that Classifies Token Replacements Accurately) architecture introduces a novel pre-training approach that differs from traditional masked language modeling (MLM) methods like BERT. Instead of training a model to predict masked tokens directly, ELECTRA uses a two-part architecture:

1. **Generator**: A smaller transformer model that performs masked language modeling to generate plausible replacements for masked tokens
2. **Discriminator**: A transformer model that learns to distinguish between original tokens and tokens replaced by the generator

This approach creates a more sample-efficient learning signal as all tokens in the sequence (not just masked ones) are used for learning.

Sources: [run_pretraining.py:37-108]()

## Generator-Discriminator Framework

```mermaid
flowchart TD
    subgraph "ELECTRA Pre-training Architecture"
        A["Masked Inputs"] --> B["Generator"]
        B --> C["Token Replacements"]
        C --> D["Fake Data"]
        D --> E["Discriminator"]
        E --> F["Detection Predictions"]
        
        G["Original Inputs"] --> D
        
        H["MLM Loss"] -->|"Backpropagation"| B
        I["Detection Loss"] -->|"Backpropagation"| E
    end
```

The core of ELECTRA is its generator-discriminator framework implemented in the `PretrainingModel` class. The workflow consists of:

1. Input text is masked according to the masking strategy
2. The generator predicts replacements for masked tokens
3. The original sequence is corrupted by replacing masked tokens with the generator's predictions
4. The discriminator receives this corrupted sequence and must classify each token as either "original" or "replaced"

This architecture is fundamentally different from BERT's approach, as it treats pre-training as a replaced token detection problem rather than a token prediction problem.

Sources: [run_pretraining.py:40-108](), [run_pretraining.py:220-241]()

## Generator Architecture Details

```mermaid
flowchart LR
    A["Masked Input"] --> B["Generator Transformer"]
    B --> C["Generator Output Representations"]
    C --> D["Token Logits Layer"]
    D --> E["Sampling Layer"]
    E --> F["Replacement Tokens"]
    
    subgraph "Generator Options"
        G["Uniform Generator"]
        H["Small Generator<br/>(reduced parameters)"]
        I["Full-Size Generator<br/>(tied with discriminator)"]
        J["Two-Tower Generator<br/>(for Electric objective)"]
    end
```

The generator in ELECTRA can be configured in multiple ways based on the configuration:

| Generator Type | Description | Configuration |
|----------------|-------------|--------------|
| Uniform Generator | Generates replacements uniformly at random | `uniform_generator=True` |
| Small Generator | Reduced-size transformer with fewer parameters | `untied_generator=True` |
| Full-Size Generator | Same architecture as discriminator with tied weights | Default setting |
| Two-Tower Generator | Special architecture for the Electric objective | `two_tower_generator=True` |

The default approach uses a smaller generator (typically 1/3 to 1/4 the size of the discriminator) to produce token replacements. The generator size is controlled by `generator_hidden_size` and `generator_layers` parameters which determine what fraction of the discriminator's size to use.

The generator transformer is implemented using the same BERT architecture as the discriminator but with reduced dimensions:

```
generator_config.hidden_size = bert_config.hidden_size * config.generator_hidden_size
generator_config.num_hidden_layers = bert_config.num_hidden_layers * config.generator_layers
```

Sources: [run_pretraining.py:56-94](), [run_pretraining.py:338-348]()

## Discriminator Architecture

```mermaid
flowchart LR
    A["Corrupted Input<br/>(with replaced tokens)"] --> B["Discriminator Transformer"]
    B --> C["Sequence Output Representations"]
    C --> D["Dense Layer"]
    D --> E["Binary Classification Layer"]
    E --> F["Token-level Real/Fake Predictions"]
    
    G["Original Input<br/>(ground truth)"] -.->|"Compare for loss calculation"| F
```

The discriminator is a transformer model that processes the entire input sequence (with some tokens replaced by the generator) and classifies each token as either original or fake. Key components include:

1. **Input Processing**: Receives corrupted input where masked tokens have been replaced with generator predictions
2. **Transformer Encoder**: Standard BERT architecture processes the input sequence 
3. **Classification Head**: A binary classifier on top of token representations that predicts whether each token is original or replaced

The discriminator outputs logits representing the probability of each token being "fake" (replaced by the generator). These are compared with the ground truth (which tokens were actually replaced) to calculate the loss.

Sources: [run_pretraining.py:99-108](), [run_pretraining.py:183-218]()

## Token Replacement Mechanism

```mermaid
flowchart TD
    A["Input Sequence"] --> B["Apply Masking"]
    B --> C["Generate Replacements"]
    
    C --> D{"For each<br/>masked token"}
    D -->|"Generator prediction"| E["Replace with<br/>generator token"]
    
    E --> F["Corrupted Sequence"]
    F --> G["Discriminator"]
    
    H["Original Sequence"] --> I["Create Labels<br/>(1=replaced, 0=original)"]
    I --> J["Detection Labels"]
    
    G --> K["Detection Predictions"]
    J --> L["Calculate Detection Loss"]
    K --> L
```

The token replacement mechanism is a critical part of ELECTRA's architecture:

1. Tokens in the input are randomly selected for masking based on the masking probability
2. The generator produces predictions for these masked positions
3. The masked tokens are replaced with the generator's predictions
4. The discriminator receives this corrupted sequence
5. Labels are created indicating which tokens are original (0) and which are replacements (1)

This process is implemented in `_get_fake_data` method, which:
- Takes the masked input and generator logits
- Samples replacement tokens from the generator's probability distribution
- Creates a corrupted sequence by replacing the masked tokens with sampled tokens
- Returns the corrupted sequence and a mask indicating which tokens were replaced

Sources: [run_pretraining.py:220-241](), [pretrain_helpers.py:62-115]()

## Pre-training Objectives

ELECTRA supports multiple training objectives that can be configured:

| Objective | Description |
|-----------|-------------|
| ELECTRA | Standard replaced token detection (default) |
| Electric | An enhanced version using log probabilities from the generator |
| MLM | Traditional masked language modeling like BERT |

The main ELECTRA objective combines:

1. **Generator Loss**: Standard masked language modeling loss
2. **Discriminator Loss**: Binary classification loss for detecting replaced tokens

The total loss is a weighted combination:
```
total_loss = config.gen_weight * generator_loss + config.disc_weight * discriminator_loss
```

For the Electric objective, the discriminator's predictions are enhanced with the generator's log probabilities, helping it better identify which tokens might be replacements.

Sources: [run_pretraining.py:95-108](), [run_pretraining.py:183-218]()

## Implementation Architecture

```mermaid
classDiagram
    class PretrainingModel {
        -_config: PretrainingConfig
        -_bert_config: BertConfig
        -total_loss
        -mlm_output
        +__init__(config, features, is_training)
        -_get_masked_lm_output()
        -_get_discriminator_output()
        -_get_fake_data()
        -_get_cloze_outputs()
    }
    
    class BertModel {
        +get_sequence_output()
        +get_embedding_table()
    }
    
    class TwoTowerClozeTransformer {
        -_sequence_output
        -_embedding_table
        +get_sequence_output()
        +get_embedding_table()
    }
    
    PretrainingModel --> BertModel : uses for generator
    PretrainingModel --> BertModel : uses for discriminator
    PretrainingModel --> TwoTowerClozeTransformer : optional
```

The implementation uses the following key components:

1. **PretrainingModel**: Main class implementing the ELECTRA pre-training architecture
   - Handles both generator and discriminator initialization
   - Calculates losses and manages the training process
   - Configures different model variants based on the configuration

2. **BertModel**: Underlying transformer architecture from BERT
   - Used for both generator and discriminator with different configurations
   - Can be configured with different sizes and parameter counts

3. **Helper Methods**:
   - `build_transformer`: Creates transformer models with the specified configuration
   - `get_generator_config`: Creates a reduced-size configuration for the generator
   - `get_token_logits`: Converts transformer outputs to token predictions
   - `get_softmax_output`: Calculates softmax probabilities and losses

The implementation supports different model sizes (small, base, large) controlled through the configuration system, with smaller models useful for debugging and larger models for state-of-the-art performance.

Sources: [run_pretraining.py:37-162](), [run_pretraining.py:318-330]()

## Training Workflow

```mermaid
flowchart TD
    A["TFRecord Files"] --> B["pretrain_data.Inputs"]
    B --> C["PretrainingModel"]
    
    C --> D["Generator"]
    C --> E["Discriminator"]
    
    F["Generator Loss"] --> G["Total Loss"]
    H["Discriminator Loss"] --> G
    
    G --> I["Optimizer"]
    I --> J["Update Generator Parameters"]
    I --> K["Update Discriminator Parameters"]
    
    L["Evaluation Metrics"] --> M["Model Checkpoints"]
```

The complete training workflow for ELECTRA pre-training:

1. **Data Loading**: TFRecord files containing tokenized text are loaded using `pretrain_data.get_input_fn`
2. **Model Initialization**: A `PretrainingModel` instance is created
3. **Forward Pass**:
   - The generator creates token replacements
   - Corrupted sequence is created by replacing tokens
   - The discriminator predicts which tokens are replaced
4. **Loss Calculation**:
   - Generator loss from masked language modeling
   - Discriminator loss from token detection
   - Weighted total loss combining both components
5. **Optimization**: The optimizer updates both models' parameters
6. **Evaluation**: Metrics like accuracy and AUC are calculated
7. **Checkpointing**: Model weights are saved periodically

The pre-training loop handles this process repeatedly over large amounts of text data until convergence.

Sources: [run_pretraining.py:351-387](), [run_pretraining.py:392-436]()

## Performance Metrics and Evaluation

ELECTRA's pre-training architecture tracks several metrics to evaluate performance:

| Metric | Description |
|--------|-------------|
| masked_lm_accuracy | Accuracy of the generator on masked token prediction |
| masked_lm_loss | Loss of the generator on masked token prediction |
| sampled_masked_lm_accuracy | Accuracy of the sampled tokens from the generator |
| disc_loss | Loss of the discriminator on token detection |
| disc_auc | Area under ROC curve for discriminator predictions |
| disc_accuracy | Overall accuracy of discriminator on token detection |
| disc_precision | Precision of discriminator's "fake" predictions |
| disc_recall | Recall of discriminator's "fake" predictions |

These metrics provide insights into both the generator's ability to create plausible replacements and the discriminator's ability to detect them, helping track pre-training progress.

Sources: [run_pretraining.py:110-162]()

## Configuration Options

The ELECTRA pre-training architecture can be configured with numerous options that affect its behavior:

| Option | Description | Default |
|--------|-------------|---------|
| uniform_generator | Use uniform random sampling instead of learned generator | False |
| untied_generator | Use a separate smaller generator instead of weight sharing | True (recommended) |
| generator_hidden_size | Size of generator as a proportion of discriminator | 0.25-0.33 |
| generator_layers | Layers in generator as a proportion of discriminator | 0.25-1.0 |
| disc_weight | Weight of discriminator loss in total loss | 50.0 |
| gen_weight | Weight of generator loss in total loss | 1.0 |
| electra_objective | Use the ELECTRA replaced token detection objective | True |
| electric_objective | Use the enhanced Electric objective | False |
| two_tower_generator | Use the two-tower generator architecture | False |

These options allow for extensive customization of the pre-training architecture to achieve different performance/efficiency trade-offs.

Sources: [run_pretraining.py:40-49](), [run_pretraining.py:56-108]()

---

# Page: Token Masking and Replacement

# Token Masking and Replacement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pretrain/pretrain_helpers.py](pretrain/pretrain_helpers.py)
- [run_pretraining.py](run_pretraining.py)

</details>



## Purpose and Scope

This document explains how token masking and replacement works in ELECTRA during pre-training. It covers the algorithm used to select which tokens to mask, how masked tokens are replaced with plausible alternatives, and how this process creates the learning signal for ELECTRA's discriminator model. For information about the overall pre-training architecture, see [ELECTRA Pre-training Architecture](#2.3.1).

## Overview

Unlike BERT's masked language modeling (MLM) approach where tokens are simply masked and then predicted, ELECTRA employs a two-step process:

1. **Masking**: Selects a percentage of input tokens to mask
2. **Replacement**: Uses a generator model to replace masked tokens with plausible alternatives

This approach allows the discriminator to learn from all input positions (not just the masked ones), resulting in more efficient pre-training.

```mermaid
flowchart LR
    A["Original Sequence"] -->|"mask()"| B["Masked Sequence"]
    B -->|"Generator"| C["Replacement Tokens"]
    C -->|"scatter_update()"| D["Corrupted Sequence"]
    D --> E["Discriminator"]
    E -->|"Classifies Real/Fake"| F["Training Signal"]
```

Sources: [run_pretraining.py:220-241](), [pretrain/pretrain_helpers.py:145-214]()

## Token Masking Process

### Selection Strategy

ELECTRA carefully selects which tokens to mask using the following criteria:

1. Ignores special tokens such as `[CLS]`, `[SEP]`, `[MASK]`
2. Only considers tokens that have an input mask value of 1
3. Uses a probability distribution to randomly sample positions

The number of tokens to mask is determined by:
- Maximum of `max_predictions_per_seq` (default: 76)
- Approximately 15% of input tokens (configurable via `mask_prob`)

```mermaid
flowchart TD
    A["Input Sequence"] --> B["Create Candidates Mask"]
    B --> C["Remove Special Tokens"]
    C --> D["Apply Input Mask"]
    D --> E["Calculate Number of Tokens to Mask"]
    E --> F["Sample Positions Based on Probability"]
    F --> G["Select Final Masked Positions"]
```

Sources: [pretrain/pretrain_helpers.py:145-166](), [pretrain/pretrain_helpers.py:130-142]()

### Masking Implementation

The masking process follows these steps:

1. Create a candidates mask identifying valid positions for masking
2. Calculate how many tokens to mask per example
3. Sample positions to mask based on a probability distribution
4. Extract the original token IDs at masked positions (to use as training targets)
5. Replace 85% of the selected positions with the special `[MASK]` token

The remaining 15% of selected positions are handled in the token replacement step.

```python
# Number of tokens to mask per example (approximately 15% of input tokens)
num_tokens = tf.cast(tf.reduce_sum(inputs.input_mask, -1), tf.float32)
num_to_predict = tf.maximum(1, tf.minimum(
    N, tf.cast(tf.round(num_tokens * mask_prob), tf.int32)))
```

Sources: [pretrain/pretrain_helpers.py:172-175](), [pretrain/pretrain_helpers.py:201-205]()

## Token Replacement Process

### Generator Predictions

After masking, ELECTRA uses a generator model to produce plausible replacements for the masked tokens:

1. The generator predicts probability distributions over vocabulary for masked positions
2. These logits are then used to sample replacement tokens

The generator can be configured in different ways:
- **Full-sized generator**: Uses the same architecture as the discriminator
- **Small generator**: A smaller model (configurable size) for efficiency
- **Uniform generator**: Samples replacements uniformly from vocabulary (used for ablation studies)

```mermaid
flowchart TD
    A["Masked Input"] --> B["Generator Model"]
    B --> C["Token Logits"]
    C -->|"sample_from_softmax()"| D["Sampled Tokens"]
    D --> E["Replace Masked Positions"]
    E --> F["Corrupted Input for Discriminator"]
    
    subgraph "Generator Types"
    G["Full-sized Generator"]
    H["Small Generator"]
    I["Uniform Generator"]
    end
    
    G & H & I --> B
```

Sources: [run_pretraining.py:56-93](), [run_pretraining.py:164-181](), [run_pretraining.py:220-241]()

### Sampling Strategy

ELECTRA uses a controlled sampling strategy for selecting replacement tokens:

1. The generator outputs logits for each masked position
2. These logits are converted to probabilities via softmax
3. Gumbel noise is added to introduce randomness
4. The resulting distribution is sampled to select replacement tokens
5. Optionally, the correct token can be excluded from possible replacements (`disallow_correct` parameter)

This approach balances between selecting likely replacements (which are harder for the discriminator to detect) and introducing sufficient variety.

```python
# Sample tokens based on generator logits
sampled_tokens = tf.stop_gradient(pretrain_helpers.sample_from_softmax(
    mlm_logits / self._config.temperature, disallow=disallow))
sampled_tokids = tf.argmax(sampled_tokens, -1, output_type=tf.int32)
```

Sources: [run_pretraining.py:226-228](), [pretrain/pretrain_helpers.py:222-229]()

## Token Scattering and Gathering

ELECTRA implements special helper functions to efficiently handle token masking and replacement operations:

| Function | Purpose |
|----------|---------|
| `gather_positions` | Extracts vectors at specific positions from sequence tensors |
| `scatter_update` | Updates specific positions in sequence tensors with new values |
| `unmask` | Reverts masked tokens back to original values |

These functions are necessary because operations involve manipulating only a small subset of tokens in the full sequence.

```mermaid
flowchart LR
    A["Original Sequence"] --> B["gather_positions()"]
    B --> C["Selected Positions"]
    C -->|"Process"| D["Updated Values"]
    D --> E["scatter_update()"]
    E --> F["Modified Sequence"]
```

Sources: [pretrain/pretrain_helpers.py:33-116](), [pretrain/pretrain_helpers.py:216-219]()

## Handling Fake Data for the Discriminator

After generating replacements, ELECTRA prepares the "fake data" for the discriminator:

1. Start with the original input sequence
2. Replace masked positions with tokens sampled from the generator
3. Create a label tensor identifying which tokens were replaced
4. Feed this corrupted input to the discriminator along with the labels

For the ELECTRA objective, a token is labeled as "fake" (1) only if it was:
1. Selected for masking, AND
2. Actually replaced with a different token than the original

```mermaid
flowchart TD
    A["Masked Sequence"] --> B["Generator Predictions"]
    B --> C["Sampled Tokens"]
    C --> D["Original Input Sequence"]
    D -->|"scatter_update()"| E["Updated Sequence"]
    
    F["Original Token IDs"] --> G["Compare with Updated IDs"]
    E --> G
    G --> H["Create 'is_fake' Labels"]
    
    E --> I["Discriminator Input"]
    H --> J["Discriminator Labels"]
    
    I & J --> K["Discriminator Model"]
```

Sources: [run_pretraining.py:220-241](), [run_pretraining.py:183-218]()

## Variants and Configuration Options

ELECTRA provides several configuration options that affect token masking and replacement:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `mask_prob` | 0.15 | Percentage of tokens to mask |
| `temperature` | 1.0 | Temperature for sampling (higher = more random) |
| `disallow_correct` | False | Whether to prevent replacing with the correct token |
| `uniform_generator` | False | Whether to use uniform sampling instead of generator |
| `untied_generator` | True | Whether generator has separate parameters from discriminator |
| `generator_hidden_size` | 0.25 | Size of generator relative to discriminator (when using small generator) |

The masking and replacement procedure is also affected by the choice of training objective:

- **ELECTRA objective**: Labels a token as fake only if it was replaced with a different token
- **Electric objective**: A variant that incorporates additional modeling components

Sources: [run_pretraining.py:226-228](), [run_pretraining.py:223-226](), [run_pretraining.py:60-93]()

## Performance Considerations

The token masking and replacement system is optimized for efficiency:

1. Operations are batched for parallel processing
2. The generator is typically smaller than the discriminator (25-50% of the size)
3. Special handling ensures tensors are correctly shaped for efficient computation
4. Masking is limited to a maximum number of tokens per sequence to control memory usage

These optimizations allow ELECTRA to train more efficiently than approaches that only learn from masked positions.

Sources: [run_pretraining.py:338-348](), [pretrain/pretrain_helpers.py:165-166]()

## Implementation Details

### Key Functions and Classes

| Component | Location | Purpose |
|-----------|----------|---------|
| `mask()` | [pretrain/pretrain_helpers.py:145-214]() | Implements dynamic masking |
| `_get_fake_data()` | [run_pretraining.py:220-241]() | Creates corrupted inputs with replacements |
| `sample_from_softmax()` | [pretrain/pretrain_helpers.py:222-229]() | Samples tokens from generator output |
| `scatter_update()` | [pretrain/pretrain_helpers.py:62-115]() | Updates specific positions in sequences |
| `PretrainingModel` | [run_pretraining.py:37-162]() | Main model implementing the ELECTRA approach |

### Data Flow

```mermaid
flowchart TD
    A["Input Sequence"] -->|"mask()"| B["Masked Sequence"]
    B -->|"_get_masked_lm_output()"| C["MLM Predictions"]
    C -->|"_get_fake_data()"| D["Fake Data"]
    D -->|"_get_discriminator_output()"| E["Discriminator Predictions"]
    
    subgraph "PretrainingModel Class"
    B
    C
    D
    E
    end
    
    F["masked_lm_positions"] --> G["gather_positions()"]
    H["model.get_sequence_output()"] --> G
    G -->|"get_token_logits()"| I["Logits for Masked Positions"]
    I -->|"get_softmax_output()"| C
```

Sources: [run_pretraining.py:37-162](), [run_pretraining.py:164-181]()

## Relationship to Other Components

Token masking and replacement is a critical component that bridges between:

1. The data preparation pipeline ([Data Preparation](#2.1))
2. The generator-discriminator architecture ([ELECTRA Pre-training Architecture](#2.3.1))
3. The overall pre-training process ([The Pre-training Process](#2.3))

It represents the core innovation of ELECTRA that enables more efficient pre-training by creating a task where the discriminator learns from all input positions.

---

# Page: Fine-tuning Pipeline

# Fine-tuning Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configure_finetuning.py](configure_finetuning.py)

</details>



The Fine-tuning Pipeline in ELECTRA provides a comprehensive framework for adapting pre-trained ELECTRA models to downstream NLP tasks. This document explains the architecture, workflow, and components involved in fine-tuning ELECTRA models on tasks such as text classification, question answering, and sequence tagging. For information about pre-training ELECTRA models, see [Pre-training Pipeline](#2).

## Overview

The fine-tuning pipeline allows you to take a pre-trained ELECTRA model and adapt it to specific downstream tasks with minimal effort. It provides abstractions for working with different task types, configuration management, and evaluation protocols. The pipeline supports running multiple fine-tuning trials with different random seeds and offers extensive customization of hyperparameters.

## Architecture

The fine-tuning pipeline consists of several key components that work together to fine-tune ELECTRA models on downstream tasks.

```mermaid
flowchart TD
    A["run_finetuning.py"] --> B["configure_finetuning.py"]
    A --> C["task_builder.py"]
    C --> D["task.py"]
    D --> E["ClassificationTask"]
    D --> F["QATask"]
    D --> G["TaggingTask"]
    A --> H["model/modeling.py"]
    B --> I["FinetuningConfig"]
    C --> J["get_tasks()"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
    style F fill:#f9f9f9,stroke:#333
    style G fill:#f9f9f9,stroke:#333
    style H fill:#f9f9f9,stroke:#333
    style I fill:#f9f9f9,stroke:#333
    style J fill:#f9f9f9,stroke:#333
```

Sources: [README.md:91-151](). [configure_finetuning.py:16-172]().

## Fine-tuning Workflow

The following diagram illustrates the workflow of the fine-tuning process from start to finish:

```mermaid
flowchart TD
    A["Pre-trained ELECTRA Model"] --> B["run_finetuning.py"]
    B --> C["Create FinetuningConfig"]
    C --> D["Create Task Instances"]
    D --> E["Load and Process Task Data"]
    E --> F["Define Model and Optimizer"]
    F --> G["Train Model"]
    G --> H["Evaluate Model"]
    H --> I["Save Model and Results"]
    
    C -.-> C1["Task-specific configs"]
    D -.-> D1["Classification/QA/Tagging"]
    E -.-> E1["TFRecord files"]
    G -.-> G1["Training loop with gradient updates"]
    H -.-> H1["Task-specific evaluation metrics"]
    I -.-> I1["Model weights and output files"]
```

Sources: [README.md:91-107]().

## Configuration System

The fine-tuning pipeline uses a comprehensive configuration system to manage hyperparameters and settings. The core of this system is the `FinetuningConfig` class defined in [configure_finetuning.py:27-172]().

### Configuration Categories

```mermaid
flowchart TD
    A["FinetuningConfig"] --> B["General Settings"]
    A --> C["Model Settings"]
    A --> D["Training Settings"]
    A --> E["Sizing Settings"]
    A --> F["Task-Specific Settings"]
    A --> G["File Paths"]
    
    B --> B1["debug, do_train, do_eval, num_trials"]
    C --> C1["model_size, task_names, vocab_size"]
    D --> D1["learning_rate, num_train_epochs, warmup_proportion"]
    E --> E1["max_seq_length, train_batch_size, eval_batch_size"]
    F --> F1["QA settings, classification settings"]
    G --> G1["model_dir, data_dir, results_txt"]
```

The configuration system follows a hierarchical approach:

1. Default settings for all models
2. Model size-specific overrides (small, base, large)
3. Task-specific overrides
4. User-provided overrides via command line arguments

Key hyperparameters include:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `model_size` | Size of the ELECTRA model (small, base, large) | "small" |
| `task_names` | List of tasks to fine-tune on | ["chunk"] |
| `learning_rate` | Learning rate for fine-tuning | 1e-4 (5e-5 for large) |
| `num_train_epochs` | Number of training epochs | 3.0 (task-dependent) |
| `max_seq_length` | Maximum sequence length | 128 (512 for QA tasks) |
| `train_batch_size` | Batch size for training | 32 |

Sources: [configure_finetuning.py:27-172](), [README.md:99-107]().

## Task Framework

The task framework provides abstractions for different types of NLP tasks. All tasks inherit from a base `Task` class and implement task-specific logic for data processing, loss computation, and evaluation.

```mermaid
flowchart TD
    A["Task (Abstract Base Class)"] --> B["ClassificationTask"]
    A --> C["QATask"]
    A --> D["TaggingTask"]
    
    B --> B1["GLUE Tasks"]
    B1 --> B11["CoLA, SST, MRPC, STS, QQP, MNLI, QNLI, RTE"]
    
    C --> C1["SQuAD Tasks"]
    C1 --> C11["SQuAD 1.1, SQuAD 2.0"]
    C --> C2["MRQA Tasks"]
    C2 --> C21["NewsQA, NaturalQS, TriviaQA, SearchQA"]
    
    D --> D1["Chunking"]
```

Each task is responsible for:
- Processing raw task data into TFRecord format
- Creating input functions for training and evaluation
- Defining task-specific loss functions
- Implementing evaluation metrics
- Formatting and saving predictions

Sources: [README.md:148-150]().

## Command Line to Execution Flow

This diagram shows how a command line invocation flows through the codebase to execute the fine-tuning process:

```mermaid
flowchart TD
    A["Command: python3 run_finetuning.py\n--data-dir $DATA_DIR\n--model-name electra_base\n--hparams '{\"task_names\": [\"mnli\"]}'"] --> B["run_finetuning.py:main()"]
    
    B --> C["Parse Arguments"]
    C --> D["Load FinetuningConfig"]
    D --> E["FinetuningConfig.__init__()"]
    
    B --> F["task_builder.get_tasks()"]
    F --> G["Create Task Instances"]
    
    B --> H["Create Model"]
    H --> I["model/modeling.py:BertModel"]
    
    B --> J["Train/Evaluate"]
    J --> K["model_fns.train_fn / eval_fn"]
    K --> L["Task.get_loss() / evaluate()"]
```

Sources: [README.md:91-107]().

## Supported Tasks

The fine-tuning pipeline supports three main categories of tasks:

### Classification Tasks

Classification tasks involve predicting a label for an input text or pair of texts. ELECTRA supports the entire GLUE benchmark suite, including:

- Single-sentence tasks (CoLA, SST-2)
- Sentence-pair tasks (MNLI, QQP, MRPC, STS-B, RTE, QNLI)

Example command to fine-tune on MNLI:
```bash
python3 run_finetuning.py --data-dir $DATA_DIR --model-name electra_base --hparams '{"model_size": "base", "task_names": ["mnli"]}'
```

Sources: [README.md:114-125]().

### Question Answering Tasks

Question answering involves finding an answer span within a context passage. ELECTRA supports:

- SQuAD 1.1 and 2.0
- MRQA shared task datasets (NewsQA, NaturalQS, TriviaQA, SearchQA)

QA tasks use special configuration settings such as:
- `max_seq_length = 512`
- `doc_stride = 128` (stride when splitting long documents)
- `max_query_length = 64` (max tokens in question)
- `n_best_size = 20` (number of predictions to keep per example)

Example command to fine-tune on SQuAD:
```bash
python3 run_finetuning.py --data-dir $DATA_DIR --model-name electra_base --hparams '{"model_size": "base", "task_names": ["squad"]}'
```

Sources: [README.md:126-140](), [configure_finetuning.py:79-92]().

### Sequence Tagging Tasks

Sequence tagging involves assigning a label to each token in a sequence. ELECTRA supports:

- Text chunking (CoNLL 2000 shared task)

Example command to fine-tune on chunking:
```bash
python3 run_finetuning.py --data-dir $DATA_DIR --model-name electra_base --hparams '{"model_size": "base", "task_names": ["chunk"]}'
```

Sources: [README.md:142-146]().

## Data Processing Pipeline

The following diagram shows how data flows through the fine-tuning pipeline:

```mermaid
flowchart TD
    A["Raw Task Data"] --> B["Task.process_raw_data()"]
    B --> C["Convert to TFRecord format"]
    C --> D["feature_spec.FeatureSpec"]
    D --> E["Task.input_fn()"]
    E --> F["tf.data.Dataset"]
    F --> G["Batched data"]
    G --> H["Model forward pass"]
    H --> I["Task-specific loss"]
    H --> J["Model predictions"]
    J --> K["Task.evaluate()"]
    K --> L["Task-specific metrics"]
```

Key components in the data processing pipeline:
- Task-specific data processors that convert raw data into examples
- Feature specifications that define how examples are encoded for the model
- Input functions that create TensorFlow datasets from processed examples
- Task-specific evaluation functions that compute relevant metrics

Sources: [README.md:148-150]().

## Adding Custom Tasks

To add a new task to the fine-tuning pipeline:

1. Implement a new task class that inherits from one of the base task classes:
   - `ClassificationTask` for classification tasks
   - `QATask` for question answering tasks
   - `TaggingTask` for sequence tagging tasks

2. Add your task to `finetune/task_builder.py` to make it available to the pipeline

3. Use `run_finetuning.py` as normal with your new task name in the `task_names` list

Example structure for a custom classification task:
```python
class MyCustomTask(ClassificationTask):
    def __init__(self, config):
        super(MyCustomTask, self).__init__(config)
        # Task-specific initialization
    
    def get_examples(self, split):
        # Process task-specific data
        
    def get_labels(self):
        # Return the list of labels
        
    def get_metric_fn(self):
        # Return a function that computes task-specific metrics
```

Sources: [README.md:148-150]().

## Performance Results

The table below shows the expected performance of ELECTRA models on various fine-tuning tasks:

| Model | CoLA | SST | MRPC | STS | QQP | MNLI | QNLI | RTE | SQuAD 1.1 | SQuAD 2.0 |
|-------|------|-----|------|-----|-----|------|------|-----|-----------|-----------|
| ELECTRA-Large | 69.1 | 96.9 | 90.8 | 92.6 | 92.4 | 90.9 | 95.0 | 88.0 | 89.7 | 88.1 |
| ELECTRA-Base | 67.7 | 95.1 | 89.5 | 91.2 | 91.5 | 88.8 | 93.2 | 82.7 | 86.8 | 80.5 |
| ELECTRA-Small | 57.0 | 91.2 | 88.0 | 87.5 | 89.0 | 81.3 | 88.4 | 66.7 | 75.8 | 70.1 |

*Note: Metrics are MCC for CoLA, Spearman correlation for STS, and accuracy for other GLUE tasks. SQuAD metrics are Exact Match (EM).*

Sources: [README.md:154-162]().

## Common Use Cases

### Fine-tuning on a GLUE Task

```bash
# Download and process GLUE data
# Run fine-tuning
python3 run_finetuning.py --data-dir $DATA_DIR --model-name electra_base --hparams '{"model_size": "base", "task_names": ["cola"]}'
```

### Fine-tuning on SQuAD

```bash
# Download SQuAD data
# Run fine-tuning
python3 run_finetuning.py --data-dir $DATA_DIR --model-name electra_base --hparams '{"model_size": "base", "task_names": ["squad"]}'
```

### Running Multiple Trials

```bash
python3 run_finetuning.py --data-dir $DATA_DIR --model-name electra_base --hparams '{"model_size": "base", "task_names": ["cola"], "num_trials": 5}'
```

### Evaluating a Fine-tuned Model

```bash
python3 run_finetuning.py --data-dir $DATA_DIR --model-name electra_base --hparams '{"model_size": "base", "task_names": ["cola"], "do_train": false, "do_eval": true, "init_checkpoint": "$DATA_DIR/models/electra_base/finetuning_models/cola_model_1"}'
```

Sources: [README.md:91-107](), [README.md:114-146]().

## Conclusion

The ELECTRA fine-tuning pipeline provides a flexible and robust framework for adapting pre-trained ELECTRA models to a wide range of downstream NLP tasks. The modular design makes it easy to add new tasks and customize the fine-tuning process to meet specific requirements. The pipeline includes comprehensive support for common task types and provides sensible defaults while allowing for extensive customization.

---

# Page: Fine-tuning Configuration

# Fine-tuning Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configure_finetuning.py](configure_finetuning.py)

</details>



This page documents the configuration system for fine-tuning pre-trained ELECTRA models on downstream tasks. It covers the structure and usage of the configuration parameters that control the fine-tuning process. For information about pre-training configuration, see [Pre-training Configuration](#2.2).

## Overview

The ELECTRA fine-tuning configuration system provides a hierarchical approach to setting hyperparameters for adapting pre-trained ELECTRA models to downstream tasks. It manages parameters related to model architecture, training procedure, evaluation, and output handling.

```mermaid
flowchart TD
    A["Pre-trained ELECTRA Model"] --> B["run_finetuning.py"]
    B --> C["Fine-tuned Model"]
    
    D["configure_finetuning.py\nFinetuningConfig"] --> B
    
    E["Task-specific Data"] --> B
    
    subgraph "Configuration Parameters"
        F["General Settings"]
        G["Model Settings"]
        H["Training Settings"]
        I["Task-specific Settings"]
        J["File Path Settings"]
    end
    
    F & G & H & I & J --> D
    
    C --> K["Classification Tasks"]
    C --> L["Question Answering"]
    C --> M["Sequence Tagging"]
```

Sources: [configure_finetuning.py:16-31](), [README.md:91-107]()

## The FinetuningConfig Class

At the core of fine-tuning configuration is the `FinetuningConfig` class defined in `configure_finetuning.py`. This class encapsulates all the hyperparameters and settings needed for fine-tuning ELECTRA models.

```mermaid
classDiagram
    class FinetuningConfig {
        +String model_name
        +String data_dir
        +Boolean debug
        +String model_size
        +List task_names
        +Dict model_hparam_overrides
        +Float learning_rate
        +Float num_train_epochs
        +init(model_name, data_dir, **kwargs)
        +update(kwargs)
    }
```

The configuration system follows a hierarchical approach, where parameters can be specified at different levels, with each level potentially overriding values from the previous level.

Sources: [configure_finetuning.py:27-172]()

## Configuration Parameter Hierarchy

ELECTRA's fine-tuning configuration uses a hierarchical approach for parameter specification, allowing for flexibility while maintaining reasonable defaults.

```mermaid
flowchart TD
    A["Default Settings"] --> B["Model Size Defaults\n(small, base, large)"]
    B --> C["Task-Specific Defaults\n(GLUE, QA, etc.)"]
    C --> D["User-Provided Overrides\n(--hparams)"]
    D --> E["Final Configuration"]
```

Parameter precedence follows this order:
1. Base defaults defined in the `FinetuningConfig` class
2. Model size-specific defaults (small, base, large)
3. Task-specific defaults (based on the selected tasks)
4. User-provided overrides via the `--hparams` argument

Sources: [configure_finetuning.py:133-166](), [README.md:98-107]()

## Key Configuration Parameters

The fine-tuning configuration system manages a wide range of parameters grouped into several categories:

### General Settings

| Parameter | Default | Description |
|-----------|---------|-------------|
| `model_name` | Required | Name of the pre-trained model |
| `debug` | `False` | Enable debug mode for quick testing |
| `num_trials` | `1` | Number of train+eval runs to perform |
| `do_train` | `True` | Whether to train a model |
| `do_eval` | `True` | Whether to evaluate the model |

Sources: [configure_finetuning.py:32-38]()

### Model Settings

| Parameter | Default | Description |
|-----------|---------|-------------|
| `model_size` | `"small"` | Model size: "small", "base", or "large" |
| `task_names` | `["chunk"]` | Tasks to train on |
| `model_hparam_overrides` | `{}` | Overrides for transformer hyperparameters |
| `embedding_size` | `None` (BERT hidden size) | Size of token embeddings |
| `vocab_size` | `30522` | Number of tokens in vocabulary |
| `do_lower_case` | `True` | Whether to lowercase input text |

Sources: [configure_finetuning.py:40-52]()

### Training Settings

| Parameter | Default | Description |
|-----------|---------|-------------|
| `learning_rate` | `1e-4` | Learning rate for training |
| `weight_decay_rate` | `0.01` | Weight decay rate for regularization |
| `layerwise_lr_decay` | `0.8` | Learning rate decay for deeper layers |
| `num_train_epochs` | `3.0` | Number of training epochs |
| `warmup_proportion` | `0.1` | Proportion of training used for warmup |
| `train_batch_size` | `32` | Batch size for training |
| `eval_batch_size` | `32` | Batch size for evaluation |

Sources: [configure_finetuning.py:53-78]()

### Task-Specific Settings

The configuration system includes specialized parameters for different task types:

#### For Question Answering Tasks

| Parameter | Default | Description |
|-----------|---------|-------------|
| `max_query_length` | `64` | Maximum tokens in question |
| `doc_stride` | `128` | Stride when splitting document |
| `max_answer_length` | `30` | Maximum answer length |
| `answerable_classifier` | `True` | Use answerable classifier (SQuAD 2.0) |
| `n_best_size` | `20` | Number of predictions per example to save |

Sources: [configure_finetuning.py:79-92]()

### TPU Settings

| Parameter | Default | Description |
|-----------|---------|-------------|
| `use_tpu` | `False` | Whether to use TPU for training |
| `num_tpu_cores` | `1` | Number of TPU cores |
| `tpu_name` | `None` | Name of the TPU to use |
| `tpu_zone` | `None` | GCE zone for the TPU |

Sources: [configure_finetuning.py:94-101]()

### File Path Settings

The configuration system automatically manages various file paths for data, checkpoints, and results:

```mermaid
flowchart TD
    A["data_dir"] --> B["raw_data_dir\n{data_dir}/finetuning_data/{task}"]
    A --> C["models_dir\n{data_dir}/models/{model_name}"]
    
    C --> D["vocab_file\n{models_dir}/vocab.txt"]
    C --> E["init_checkpoint\n{models_dir}"]
    C --> F["model_dir\n{models_dir}/finetuning_models/{tasks}_model"]
    C --> G["results_dir\n{models_dir}/results"]
    
    G --> H["results_txt\n{results_dir}/{tasks}_results.txt"]
    G --> I["results_pkl\n{results_dir}/{tasks}_results.pkl"]
    G --> J["qa_topdir\n{results_dir}/{tasks}_qa"]
    
    J --> K["qa_eval_file\n{qa_topdir}/{task}_eval.json"]
    J --> L["qa_preds_file\n{qa_topdir}/{task}_preds.json"]
```

Sources: [configure_finetuning.py:102-128]()

## Task-Specific Default Configurations

The configuration system automatically adjusts parameters based on the specific task(s) being performed:

### Single-Task Models

When fine-tuning for a single task, the system applies task-specific defaults:

| Task | Special Configuration |
|------|----------------------|
| RTE/STS | `num_train_epochs = 10.0` |
| SQuAD/QA | `max_seq_length = 512`, `num_train_epochs = 2.0` |
| Chunking | `max_seq_length = 256` |
| Other tasks | `num_train_epochs = 3.0` |

Sources: [configure_finetuning.py:133-146]()

### Model Size-Specific Defaults

The system also adjusts parameters based on the model size:

| Model Size | Special Configuration |
|------------|----------------------|
| Large | `learning_rate = 5e-5`, `layerwise_lr_decay = 0.9` |
| Small | `embedding_size = 128` |
| Base | Default values |

Sources: [configure_finetuning.py:148-153]()

## Using the Configuration System

### Command-line Usage

The fine-tuning configuration is provided to `run_finetuning.py` through the `--hparams` argument:

```
python3 run_finetuning.py --data-dir $DATA_DIR --model-name electra_base --hparams '{"model_size": "base", "task_names": ["mnli"]}'
```

The `--hparams` argument accepts either:
1. A JSON string containing configuration parameters
2. A path to a JSON file containing configuration parameters

Sources: [README.md:91-107]()

### Configuration for Common Tasks

Examples of task-specific configurations:

#### GLUE Tasks

```
python3 run_finetuning.py --data-dir $DATA_DIR --model-name electra_base --hparams '{"model_size": "base", "task_names": ["mnli"]}'
```

#### Question Answering (SQuAD)

```
python3 run_finetuning.py --data-dir $DATA_DIR --model-name electra_base --hparams '{"model_size": "base", "task_names": ["squad"]}'
```

#### Sequence Tagging (Chunking)

```
python3 run_finetuning.py --data-dir $DATA_DIR --model-name electra_base --hparams '{"model_size": "base", "task_names": ["chunk"]}'
```

Sources: [README.md:117-146]()

### Debug Mode

Setting `"debug": true` in the configuration enables debug mode, which:
- Uses minimal processing for quick iteration
- Disables use of existing TFRecords
- Sets the number of trials to 1
- Enables logging of examples
- Sets smaller batch size and fewer epochs

Sources: [configure_finetuning.py:155-163]()

## Extending the Configuration

To add custom parameters to the configuration:
1. Define the parameter in the `FinetuningConfig` class with a default value
2. Provide your value in the `--hparams` argument
3. Access the parameter in your code through the config object

When adding a new task, you can also define task-specific configuration defaults by extending the task-specific section in `configure_finetuning.py`.

Sources: [README.md:148-150](), [configure_finetuning.py:133-147]()

---

# Page: Supported Tasks

# Supported Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [finetune/classification/classification_tasks.py](finetune/classification/classification_tasks.py)

</details>



This document provides a comprehensive overview of the downstream tasks supported by the ELECTRA repository for fine-tuning pre-trained ELECTRA models. For information about the fine-tuning configuration options, see [Fine-tuning Configuration](#3.1). For details about the fine-tuning process itself, see [The Fine-tuning Process](#3).

## Task Categories

ELECTRA supports three main categories of NLP tasks that can be used for fine-tuning pre-trained models:

1. **Classification Tasks**: Tasks where the model predicts a single label or score for an input text.
2. **Question Answering Tasks**: Tasks where the model finds answers to questions in a given context.
3. **Sequence Tagging Tasks**: Tasks where the model assigns a label to each token in the input sequence.

```mermaid
flowchart TD
    A["Task Hierarchy"] --> B["Classification Tasks"]
    A --> C["Question Answering Tasks"]
    A --> D["Sequence Tagging Tasks"]
    
    B --> B1["Single-Sentence Classification<br>(e.g., SST, CoLA)"]
    B --> B2["Sentence-Pair Classification<br>(e.g., MNLI, MRPC, QQP)"]
    B --> B3["Regression Tasks<br>(e.g., STS)"]
    
    C --> C1["Extractive QA<br>(e.g., SQuAD)"]
    C --> C2["MRQA Tasks<br>(e.g., NewsQA, TriviaQA)"]
    
    D --> D1["Chunking"]
    
    subgraph "Code Implementation"
        E["Task Abstractions"]
        E --> E1["ClassificationTask"]
        E --> E2["RegressionTask"] 
        E --> E3["QATask"]
        E --> E4["TaggingTask"]
    end
```

Sources: [README.md:128-146](), [finetune/classification/classification_tasks.py:241-294]()

## Task Implementation Architecture

The repository implements a modular architecture for tasks, with abstract base classes that handle common functionality and concrete implementations for specific benchmarks:

```mermaid
classDiagram
    class Task {
        <<abstract>>
        +get_examples(split)
        +get_scorer()
        +get_prediction_module()
        +get_feature_specs()
    }
    
    class SingleOutputTask {
        <<abstract>>
        +featurize(example)
        +_create_examples(lines, split)
        +_add_features(features, example, log)
    }
    
    class ClassificationTask {
        +get_prediction_module()
        +get_scorer()
    }
    
    class RegressionTask {
        +get_prediction_module()
        +get_scorer()
    }
    
    class QATask {
        +get_prediction_module()
        +get_scorer()
    }
    
    class TaggingTask {
        +get_prediction_module()
        +get_scorer()
    }
    
    Task <|-- SingleOutputTask
    SingleOutputTask <|-- ClassificationTask
    SingleOutputTask <|-- RegressionTask
    Task <|-- QATask
    Task <|-- TaggingTask
    
    ClassificationTask <|-- MNLI
    ClassificationTask <|-- MRPC
    ClassificationTask <|-- CoLA
    ClassificationTask <|-- SST
    ClassificationTask <|-- QQP
    ClassificationTask <|-- RTE
    ClassificationTask <|-- QNLI
    
    RegressionTask <|-- STS
```

Sources: [finetune/classification/classification_tasks.py:34-440]()

## Classification Tasks

Classification tasks involve predicting a single label or score for the input text. ELECTRA supports all tasks in the GLUE (General Language Understanding Evaluation) benchmark.

### Single-Sentence Classification

Tasks where the model assigns a label to a single input sentence:

| Task | Description | Metric |
|------|-------------|--------|
| **SST-2** | Stanford Sentiment Treebank: Binary sentiment classification of sentences from movie reviews | Accuracy |
| **CoLA** | Corpus of Linguistic Acceptability: Binary classification of whether sentences are grammatically acceptable | Matthew's Correlation Coefficient (MCC) |

Sources: [finetune/classification/classification_tasks.py:364-388]()

### Sentence-Pair Classification

Tasks that involve classifying the relationship between two sentences:

| Task | Description | Metric |
|------|-------------|--------|
| **MNLI** | Multi-Genre Natural Language Inference: Determining whether a premise entails, contradicts, or is neutral to a hypothesis | Accuracy |
| **QQP** | Quora Question Pairs: Determining whether two questions are semantically equivalent | Accuracy |
| **QNLI** | Question Natural Language Inference: Determining whether a sentence contains the answer to a question | Accuracy |
| **RTE** | Recognizing Textual Entailment: Determining whether a sentence entails another | Accuracy |
| **MRPC** | Microsoft Research Paraphrase Corpus: Identifying whether sentence pairs are paraphrases | Accuracy |

Sources: [finetune/classification/classification_tasks.py:325-421]()

### Regression Tasks

Tasks that involve predicting a continuous score:

| Task | Description | Metric |
|------|-------------|--------|
| **STS-B** | Semantic Textual Similarity Benchmark: Predicting the similarity between sentence pairs on a scale from 0 to 5 | Spearman correlation |

Sources: [finetune/classification/classification_tasks.py:424-439]()

## Question Answering Tasks

Question Answering tasks involve finding answers to questions in a given context. ELECTRA supports several popular QA benchmarks:

| Task | Description | Metric |
|------|-------------|--------|
| **SQuAD 1.1** | Stanford Question Answering Dataset: Finding the answer to a question within a paragraph of text, where answers are always present | Exact Match (EM), F1 |
| **SQuAD 2.0** | An extension of SQuAD 1.1 that also includes unanswerable questions | Exact Match (EM), F1 |
| **MRQA Tasks** | Various QA datasets from the MRQA shared task, including NewsQA, NaturalQA, TriviaQA, and SearchQA | Exact Match (EM), F1 |

Sources: [README.md:126-139]()

## Sequence Tagging Tasks

Sequence Tagging tasks involve assigning a label to each token in the input:

| Task | Description | Metric |
|------|-------------|--------|
| **Chunking** | CoNLL-2000 shared task: Dividing text into syntactically related non-overlapping groups of words (chunks) | F1 score |

Sources: [README.md:142-146]()

## Fine-tuning Workflow

The following diagram illustrates the workflow for fine-tuning ELECTRA on downstream tasks:

```mermaid
flowchart TD
    A["Pre-trained ELECTRA Model"] --> B["run_finetuning.py"]
    
    B -->|"Classification"| C["ClassificationTask"]
    B -->|"Question Answering"| D["QATask"]
    B -->|"Sequence Tagging"| E["TaggingTask"]
    
    C --> C1["Fine-tuned Classification Model"]
    D --> D1["Fine-tuned QA Model"]
    E --> E1["Fine-tuned Tagging Model"]
    
    subgraph "Input Processing"
        F["Raw Data"] --> G["TFRecord Files"]
        G --> B
    end
    
    subgraph "Configuration"
        H["configure_finetuning.py"] --> B
    end
    
    subgraph "Evaluation"
        I["Classification Metrics<br>(Accuracy, MCC)"]
        J["QA Metrics<br>(EM, F1)"]
        K["Tagging Metrics<br>(F1)"]
        
        C1 --> I
        D1 --> J
        E1 --> K
    end
```

Sources: [README.md:92-146]()

## Adding Custom Tasks

The ELECTRA repository provides a modular framework that makes it easy to add new tasks. To implement a new task:

1. Create a new task class by inheriting from one of the base task classes:
   - `ClassificationTask` for text classification
   - `QATask` for question answering
   - `TaggingTask` for sequence tagging

2. Add the task to `finetune/task_builder.py`

3. Implement the required methods including:
   - `_create_examples`: Process raw data into examples
   - `get_examples`: Return examples for a specific split
   - `get_scorer`: Return the appropriate evaluation metric

4. Use the same tokenizer as BERT for preprocessing data

```mermaid
flowchart TD
    A["Create Task Class"] --> B["Inherit from Task Base Class"]
    B --> C["Implement Required Methods"]
    C --> D["Add to task_builder.py"]
    D --> E["Run Fine-tuning with New Task"]
    
    subgraph "Required Methods"
        F["_create_examples()"]
        G["get_examples()"]
        H["get_scorer()"]
        I["get_prediction_module()"]
    end
    
    C --> F & G & H & I
```

Sources: [README.md:148-150]()

## Performance on Supported Tasks

ELECTRA achieves strong performance across all supported tasks. The table below shows the performance of ELECTRA models of different sizes on various tasks:

| Model | CoLA | SST | MRPC | STS | QQP | MNLI | QNLI | RTE | SQuAD 1.1 | SQuAD 2.0 | Chunking |
|-------|------|-----|------|-----|-----|------|------|-----|-----------|-----------|----------|
| ELECTRA-Large | 69.1 | 96.9 | 90.8 | 92.6 | 92.4 | 90.9 | 95.0 | 88.0 | 89.7 | 88.1 | 97.2 |
| ELECTRA-Base | 67.7 | 95.1 | 89.5 | 91.2 | 91.5 | 88.8 | 93.2 | 82.7 | 86.8 | 80.5 | 97.1 |
| ELECTRA-Small | 57.0 | 91.2 | 88.0 | 87.5 | 89.0 | 81.3 | 88.4 | 66.7 | 75.8 | 70.1 | 96.5 |

Sources: [README.md:154-162]()

---

# Page: Classification Tasks

# Classification Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune/classification/classification_metrics.py](finetune/classification/classification_metrics.py)
- [finetune/classification/classification_tasks.py](finetune/classification/classification_tasks.py)

</details>



This document details how to fine-tune ELECTRA models on text classification tasks, where the goal is to assign a single categorical label to input text. Classification tasks represent one of the three major categories of fine-tuning supported by ELECTRA, alongside [Question Answering](#3.2.2) and [Sequence Tagging](#3.2.3). 

## Overview of Classification in ELECTRA

Classification tasks involve assigning discrete labels to text inputs, such as determining sentiment (positive/negative), identifying textual entailment, or categorizing text by topic. ELECTRA provides a flexible framework for these tasks through its `ClassificationTask` class.

```mermaid
flowchart TD
    A["Raw Text Input"] --> B["Tokenization"]
    B --> C["Feature Creation"]
    C --> D["ELECTRA Model"]
    D --> E["Classification Layer"]
    E --> F["Label Prediction"]
    
    subgraph "ClassificationTask Components"
        B
        C
        E
        F
    end
```

Sources: [finetune/classification/classification_tasks.py:241-294]()

## Classification Task Architecture

The classification functionality in ELECTRA is built on a hierarchical class structure:

```mermaid
classDiagram
    Task <|-- SingleOutputTask
    SingleOutputTask <|-- ClassificationTask
    SingleOutputTask <|-- RegressionTask
    ClassificationTask <|-- MNLI
    ClassificationTask <|-- MRPC
    ClassificationTask <|-- CoLA
    ClassificationTask <|-- SST
    ClassificationTask <|-- QQP
    ClassificationTask <|-- RTE
    ClassificationTask <|-- QNLI
    RegressionTask <|-- STS
    
    class Task {
        <<Abstract>>
        +get_examples()
        +featurize()
        +get_scorer()
    }
    
    class SingleOutputTask {
        <<Abstract>>
        +_tokenizer
        +featurize()
        +_create_examples()
        +_add_features()
    }
    
    class ClassificationTask {
        <<Abstract>>
        +_label_list
        +get_prediction_module()
        +get_feature_specs()
        +get_scorer()
    }
    
    class RegressionTask {
        <<Abstract>>
        +_min_value
        +_max_value
        +get_prediction_module()
    }
```

Sources: [finetune/classification/classification_tasks.py:46-240](), [finetune/classification/classification_tasks.py:241-294](), [finetune/classification/classification_tasks.py:188-238]()

### Base Classification Task Class

The `ClassificationTask` class ([finetune/classification/classification_tasks.py:241-294]()) provides core functionality for text classification:

- Creating labeled examples from raw data
- Converting text into input features for the ELECTRA model
- Generating predictions using the ELECTRA embeddings
- Evaluating classification performance

It inherits from `SingleOutputTask`, which handles general text processing tasks with a single output per input example.

### Key Components of a Classification Task

1. **Label List**: Each classification task defines a list of possible class labels
2. **Example Creation**: Methods to parse data files and create `InputExample` objects
3. **Feature Generation**: Conversion of text to token IDs, attention masks, etc.
4. **Prediction Module**: A dense classification layer on top of ELECTRA's pooled output
5. **Evaluation Metric**: Each task has an associated scorer for evaluation

## Supported Classification Tasks

ELECTRA provides implementations for all classification tasks in the GLUE (General Language Understanding Evaluation) benchmark:

| Task | Name | Description | Labels | Evaluation Metric |
|------|------|-------------|--------|-------------------|
| MNLI | Multi-Genre Natural Language Inference | Determine if a premise entails a hypothesis | contradiction, entailment, neutral | Accuracy |
| MRPC | Microsoft Research Paraphrase Corpus | Identify if two sentences are paraphrases | 0, 1 | Accuracy |
| CoLA | Corpus of Linguistic Acceptability | Judge if a sentence is grammatically acceptable | 0, 1 | Matthews Correlation |
| SST | Stanford Sentiment Treebank | Determine the sentiment of a sentence | 0, 1 | Accuracy |
| QQP | Quora Question Pairs | Determine if two questions are semantically equivalent | 0, 1 | Accuracy |
| RTE | Recognizing Textual Entailment | Determine if a text entails another | entailment, not_entailment | Accuracy |
| QNLI | Question Natural Language Inference | Determine if a text contains the answer to a question | entailment, not_entailment | Accuracy |
| STS-B | Semantic Textual Similarity Benchmark | Determine the similarity between two sentences | Continuous score (0-5) | Pearson/Spearman |

Sources: [finetune/classification/classification_tasks.py:325-439]()

## Classification Workflow

The process of fine-tuning ELECTRA on a classification task follows these steps:

```mermaid
flowchart TD
    A["TSV Data Files"] --> B["read_tsv()"]
    B --> C["_create_examples()"]
    C --> D["InputExample Objects"]
    D --> E["featurize()"]
    E --> F["TFRecord Features"]
    F --> G["ELECTRA Model"]
    G --> H["get_pooled_output()"]
    H --> I["Classification Layer"]
    I --> J["Predictions"]
    J --> K["Evaluation"]
    
    subgraph "Data Loading"
        A
        B
        C
        D
    end
    
    subgraph "Feature Creation"
        E
        F
    end
    
    subgraph "Model Prediction"
        G
        H
        I
        J
    end
    
    subgraph "Scoring"
        K
    end
```

Sources: [finetune/classification/classification_tasks.py:56-177](), [finetune/classification/classification_tasks.py:267-294]()

### 1. Data Loading and Example Creation

Classification tasks read input data from TSV files using the `read_tsv()` function. The task-specific `_create_examples()` method then converts this data into `InputExample` objects:

```python
# Example structure
InputExample(
    eid=unique_id,
    task_name="task_name",
    text_a="First text input",
    text_b="Optional second text input",
    label="label"
)
```

Sources: [finetune/classification/classification_tasks.py:35-43](), [finetune/classification/classification_tasks.py:313-322]()

### 2. Feature Generation

The `featurize()` method ([finetune/classification/classification_tasks.py:65-150]()) converts text examples into numerical features for the model:
- Tokenizes input text
- Truncates sequences to maximum length
- Adds special tokens ([CLS], [SEP])
- Converts tokens to IDs
- Creates attention masks and segment IDs
- Adds task-specific features like label IDs

### 3. Model Prediction

The classification task implements a `get_prediction_module()` method that:
1. Takes the pooled output from ELECTRA (the [CLS] token representation)
2. Applies dropout during training (keep_prob=0.9)
3. Adds a dense classification layer to predict logits for each class
4. Calculates softmax probabilities and cross-entropy loss
5. Returns losses and output dict with predictions

```mermaid
flowchart LR
    A["ELECTRA\nPooled Output"] --> B["Dropout\n(Training Only)"]
    B --> C["Dense Layer\n(logits)"]
    C --> D["Log Softmax"]
    D --> E["Cross-Entropy Loss"]
    
    C --> F["Argmax"]
    F --> G["Class Prediction"]
```

Sources: [finetune/classification/classification_tasks.py:267-290]()

### 4. Evaluation

Classification tasks use different scorers from `classification_metrics.py`:
- `AccuracyScorer`: Most classification tasks use accuracy
- `MCCScorer`: CoLA uses Matthews Correlation Coefficient
- `F1Scorer`: For binary classification with F1 reporting
- `RegressionScorer`: For STS-B and other regression tasks

Sources: [finetune/classification/classification_metrics.py:30-116]()

## How to Define a Custom Classification Task

To create a custom classification task, subclass `ClassificationTask` and implement:

1. `__init__`: Define your task name, tokenizer, and label list
2. `_create_examples`: Parse your specific data format
3. Optional: Override `get_scorer()` if you need a different evaluation metric

Example structure for a custom classification task:

```python
class MyClassificationTask(ClassificationTask):
    def __init__(self, config, tokenizer):
        super(MyClassificationTask, self).__init__(
            config, "my_task", tokenizer, ["label1", "label2"]
        )
    
    def _create_examples(self, lines, split):
        # Convert your data format to InputExample objects
        return self._load_glue(lines, split, text_a_column, text_b_column, 
                               label_column, skip_header)
```

## Integrating with run_finetuning.py

When fine-tuning ELECTRA on a classification task, the process is managed by `run_finetuning.py`, which:

1. Creates the appropriate task object based on the configuration
2. Loads pre-trained ELECTRA weights
3. Builds the fine-tuning graph with the task's prediction module
4. Trains the model, applying task-specific learning rates and strategies
5. Evaluates using the task's scorer
6. Outputs predictions and metrics

Sources: [finetune/classification/classification_tasks.py:241-294]()

## Classification Metrics

ELECTRA provides several metrics for evaluating classification tasks:

```mermaid
classDiagram
    Scorer <|-- SentenceLevelScorer
    SentenceLevelScorer <|-- AccuracyScorer
    SentenceLevelScorer <|-- F1Scorer
    SentenceLevelScorer <|-- MCCScorer
    SentenceLevelScorer <|-- RegressionScorer
    
    class Scorer {
        <<Abstract>>
        +update()
        +get_results()
    }
    
    class SentenceLevelScorer {
        <<Abstract>>
        +_total_loss
        +_true_labels
        +_preds
        +update()
        +get_loss()
    }
    
    class AccuracyScorer {
        +_get_results()
    }
    
    class F1Scorer {
        +_positive_label
        +_get_results()
    }
    
    class MCCScorer {
        +_get_results()
    }
    
    class RegressionScorer {
        +_get_results()
    }
```

Sources: [finetune/classification/classification_metrics.py:30-116]()

Each scorer:
1. Collects predictions and true labels via `update()`
2. Calculates task-specific metrics via `_get_results()`
3. Reports metrics like accuracy, F1, MCC, or correlation coefficients

## Conclusion

ELECTRA's classification framework provides a robust and extensible system for fine-tuning on a wide range of text classification tasks. The modular design makes it easy to implement new tasks while leveraging the strong language representations from the pre-trained ELECTRA model.

For information on other fine-tuning tasks, see [Question Answering](#3.2.2) and [Sequence Tagging](#3.2.3).

---

# Page: Question Answering

# Question Answering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [finetune/feature_spec.py](finetune/feature_spec.py)

</details>



## Purpose and Scope

This document details how to fine-tune ELECTRA models for question answering (QA) tasks using the ELECTRA repository. It covers the supported QA datasets, the implementation architecture, the fine-tuning process, and expected performance metrics. For information about fine-tuning ELECTRA on classification tasks, see [Classification Tasks](#3.2.1). For sequence tagging tasks, see [Sequence Tagging](#3.2.3).

## Overview of Question Answering in ELECTRA

The ELECTRA repository supports fine-tuning pre-trained ELECTRA models on extractive question answering tasks, where the model identifies a span of text in a given context that answers a question. Several benchmark datasets are supported, with the primary focus on the SQuAD (Stanford Question Answering Dataset) variants and the MRQA shared task datasets.

### Diagram: Question Answering Workflow

```mermaid
flowchart LR
    subgraph "Input"
        A["Question"] --> C
        B["Context Passage"] --> C
        C["QATask.convert_examples_to_features()"]
    end
    
    C --> D["TFRecord Files"]
    D --> E["run_finetuning.py"]
    
    subgraph "Model Processing"
        E --> F["ELECTRA\nModel"]
        F --> G["Start/End\nPosition Logits"]
    end
    
    G --> H["Answer Extraction\nand Evaluation"]
    H --> I["EM/F1 Metrics"]
    
    J["configure_finetuning.py"] --> E
```

Sources: [README.md:126-140]()

## Supported QA Datasets

ELECTRA supports the following question answering datasets out of the box:

| Dataset | Description | Setup Path |
|---------|-------------|------------|
| SQuAD 1.1 | Stanford Question Answering Dataset v1.1 | `$DATA_DIR/finetuning_data/squadv1/(train\|dev).json` |
| SQuAD 2.0 | Extended version with unanswerable questions | `$DATA_DIR/finetuning_data/squad/(train\|dev).json` |
| MRQA Tasks | Including NewsQA, NaturalQS, TriviaQA, SearchQA | `$DATA_DIR/finetuning_data/(newsqa\|naturalqs\|triviaqa\|searchqa)/(train\|dev).jsonl` |

The repository uses the official evaluation code from the SQuAD authors and the MRQA shared task to compute metrics, ensuring compatibility with standard benchmarks.

Sources: [README.md:130-139]()

## QA Task Architecture

The QA implementation in ELECTRA follows the standard approach for extractive QA, where:

1. The question and context passage are tokenized and fed into the model
2. The model predicts the start and end positions of the answer in the context
3. Evaluation is done using Exact Match (EM) and F1 metrics

### Diagram: QA Task Implementation

```mermaid
classDiagram
    class Task {
        +get_examples()
        +get_scorer()
        +get_prediction_module()
    }
    class QATask {
        +convert_examples_to_features()
        +get_scorer()
        +get_feature_specs()
    }
    class SQuADTask {
        +name
        +examples
        +process_data()
    }
    class MRQATask {
        +name
        +examples
        +process_data()
    }
    
    Task <|-- QATask
    QATask <|-- SQuADTask
    QATask <|-- MRQATask
```

The QA implementation inherits from the base `Task` class and specializes it for question answering needs. The main `QATask` class provides common functionality for all QA datasets, while specific implementations like `SQuADTask` handle dataset-specific formatting and evaluation.

### Input Features

QA tasks require several input features:

```
Shared features:
- input_ids: tokenized question and context
- input_mask: masking for padding tokens
- segment_ids: indicating question vs. context
- task_id: identifies the specific task

QA-specific features:
- start_positions: ground truth start position of answer
- end_positions: ground truth end position of answer
```

Sources: [finetune/feature_spec.py:28-36]()

## Fine-tuning for Question Answering

### Data Processing Flow

Before fine-tuning, QA datasets need to be properly formatted and processed:

```mermaid
flowchart TD
    A["Raw QA Dataset\n(JSON/JSONL)"] --> B["QATask.get_examples()"]
    B --> C["Example Objects"]
    C --> D["QATask.convert_examples_to_features()"]
    D --> E["Feature Objects"]
    E --> F["TFRecord Writer"]
    F --> G["TFRecord Files"]
    G --> H["run_finetuning.py"]
```

### Running QA Fine-tuning

To fine-tune ELECTRA on a QA task, use the following command:

```
python3 run_finetuning.py --data-dir $DATA_DIR --model-name electra_base --hparams '{"model_size": "base", "task_names": ["squad"]}'
```

Where:
- `--data-dir`: Directory containing the data and where the model will be saved
- `--model-name`: Name of the pre-trained ELECTRA model
- `--hparams`: Task configuration (JSON format)

Sources: [README.md:126-140]()

## QA Model Architecture

The QA task uses the pre-trained ELECTRA encoder and adds a simple span prediction head on top:

```mermaid
flowchart TD
    A["Question + Context"] --> B["Tokenizer"]
    B --> C["ELECTRA Encoder"]
    C --> D["Token Representations"]
    D --> E["Start Position Logits"]
    D --> F["End Position Logits"]
    E --> G["Softmax"]
    F --> H["Softmax"]
    G --> I["Start Position"]
    H --> J["End Position"]
    I --> K["Answer Extraction"]
    J --> K
```

The model processes the concatenated question and context, and produces two sets of logits:
1. Start position logits: Scores for each token being the start of the answer
2. End position logits: Scores for each token being the end of the answer

During training, the model minimizes the cross-entropy loss between predicted and ground truth start/end positions. For inference, the model selects the highest-scoring span from the context as the answer.

## Performance and Evaluation

### Metrics

Question answering tasks are evaluated using:

1. **Exact Match (EM)**: Binary measure of whether the predicted answer exactly matches the ground truth
2. **F1 Score**: Harmonic mean of precision and recall at the token level, measuring partial overlap

### Expected Results

Performance of ELECTRA models on QA tasks:

| Model | SQuAD 1.1 (EM) | SQuAD 2.0 (EM) |
|-------|----------------|----------------|
| ELECTRA-Large | 89.7 | 88.1 |
| ELECTRA-Base | 86.8 | 80.5 |
| ELECTRA-Small | 75.8 | 70.1 |

These results are based on the model's performance on the dev set for the respective tasks.

Sources: [README.md:154-162]()

## Best Practices

When fine-tuning ELECTRA for question answering tasks, consider these recommendations:

1. **Model Size**: Larger models generally perform better on QA tasks, with ELECTRA-Large offering state-of-the-art performance
2. **Sequence Length**: QA tasks often require longer contexts, so ensure the `max_seq_length` is adequate for your dataset
3. **Learning Rate**: QA tasks may benefit from slightly lower learning rates, typically in the 1e-5 to 3e-5 range
4. **Batch Size**: Use the largest batch size that fits in your GPU/TPU memory
5. **Training Steps**: QA tasks typically require 2-3 epochs for optimal performance

## Extending to Custom QA Tasks

To implement a custom QA task:

1. Create a new class that inherits from `QATask`
2. Implement the required methods for data processing and evaluation
3. Add the task to the task builder
4. Use the standard fine-tuning script with your new task name

Sources: [README.md:148-150]()

---

# Page: Sequence Tagging

# Sequence Tagging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [finetune/feature_spec.py](finetune/feature_spec.py)

</details>



This page documents how to fine-tune ELECTRA models on sequence tagging tasks, where each token in a text sequence is assigned a label. Examples of sequence tagging tasks include part-of-speech tagging, named entity recognition, and text chunking. For information about other fine-tuning tasks, see [Classification Tasks](#3.2.1) and [Question Answering](#3.2.2).

## Overview

Sequence tagging is implemented as one of the three main task types in the ELECTRA fine-tuning framework, alongside classification and question answering tasks. The framework provides a specialized `TaggingTask` class that handles:

1. Processing raw sequence tagging data
2. Creating model features for tagging tasks
3. Fine-tuning pre-trained ELECTRA models
4. Evaluating model performance using task-specific metrics

```mermaid
flowchart TD
    A["Raw Sequence<br/>Tagging Data"] --> B["TaggingTask<br/>Processor"]
    B --> C["TF Features<br/>(Tokens + Tags)"]
    D["Pre-trained<br/>ELECTRA Model"] --> E["Fine-tuning<br/>Process"]
    C --> E
    E --> F["Tagged<br/>Output Sequences"]
    F --> G["Evaluation<br/>(F1 Score)"]
```

Sources: [README.md:142-146]()

## Supported Tasks

ELECTRA officially supports the CoNLL-2000 text chunking task as a sequence tagging example. Chunking involves dividing text into syntactically related non-overlapping groups of words (like noun phrases, verb phrases, etc.).

| Task | Description | Dataset | Metric |
|------|-------------|---------|--------|
| Chunking | Identify syntactic constituent chunks | CoNLL-2000 | F1 Score |

As shown in the repository's benchmark results, ELECTRA models perform exceptionally well on chunking:

| Model | Chunking F1 Score |
|-------|-------------------|
| ELECTRA-Large | 97.2 |
| ELECTRA-Base | 97.1 |
| ELECTRA-Small | 96.5 |

Sources: [README.md:156-162]()

## Implementation Architecture

The sequence tagging implementation follows a class hierarchy that integrates with the overall fine-tuning framework. The `TaggingTask` class inherits from the base `Task` class and provides specialized methods for sequence tagging operations.

```mermaid
classDiagram
    Task <|-- TaggingTask
    TaggingTask <|-- ChunkingTask
    Task: +__init__(config, tokenizer)
    Task: +get_examples(split)
    Task: +get_scorer()
    Task: +create_model()
    Task: +evaluate()
    TaggingTask: +get_tag_id(tag)
    TaggingTask: +create_model()
    TaggingTask: +create_predictions()
    ChunkingTask: +name = "chunk"
    ChunkingTask: +data_dir = ".../finetuning_data/chunk"
    ChunkingTask: +get_examples(split)
```

Sources: [README.md:148-150]()

## Input Data Format

Sequence tagging tasks in ELECTRA use a standard format where each line contains a token and its tag, with empty lines separating sequences. For example, in the CoNLL-2000 chunking task:

```
He PRP B-NP
reckons VBZ B-VP
the DT B-NP
current JJ I-NP
account NN I-NP
deficit NN I-NP

Forecasts NNS B-NP
...
```

The system processes this format into TensorFlow features that include:

1. Standard BERT/ELECTRA inputs: `input_ids`, `input_mask`, `segment_ids`
2. Sequence tagging specific features: `label_ids` for the tags of each token

```mermaid
flowchart TD
    A["Raw Text<br/>with Tags"] --> B["TaggingTask<br/>Processor"]
    B --> C["Tokenizer"]
    C --> D["WordPiece<br/>Tokens"]
    B --> E["Tag<br/>Processor"]
    D & E --> F["Feature<br/>Generator"]
    F --> G["TF Features"]
    
    subgraph "Features"
        H["input_ids"]
        I["input_mask"]
        J["segment_ids"]
        K["label_ids"]
    end
    
    G --> H & I & J & K
```

Sources: [finetune/feature_spec.py:28-35]()

## Fine-tuning Process

To fine-tune an ELECTRA model on sequence tagging tasks, use the `run_finetuning.py` script with appropriate parameters:

```bash
python3 run_finetuning.py --data-dir $DATA_DIR --model-name electra_base --hparams '{"model_size": "base", "task_names": ["chunk"]}'
```

The script follows these steps:

1. Loads the pre-trained ELECTRA model
2. Creates a `TaggingTask` instance for the specified task
3. Processes the training data into features
4. Fine-tunes the model using the tagging objective
5. Evaluates the model on the dev set

```mermaid
flowchart LR
    A["run_finetuning.py"] --> B["Load ELECTRA<br/>Model"]
    A --> C["Create<br/>TaggingTask"]
    C --> D["Process<br/>Training Data"]
    B & D --> E["Fine-tune<br/>Model"]
    E --> F["Save<br/>Checkpoint"]
    F --> G["Evaluate<br/>on Dev Set"]
```

Sources: [README.md:142-146]()

## Model Architecture for Sequence Tagging

The sequence tagging model built on top of ELECTRA uses a simple but effective approach:

1. The pre-trained ELECTRA encoder processes the input sequence
2. A linear layer is applied to the token representations to predict tag logits
3. Softmax is applied to get tag probabilities for each token position
4. CRF (Conditional Random Field) may optionally be used to model tag transitions

```mermaid
flowchart TD
    A["Input Tokens"] --> B["ELECTRA<br/>Encoder"]
    B --> C["Token<br/>Representations"]
    C --> D["Linear<br/>Classification Layer"]
    D --> E["Tag Logits"]
    E --> F["Tag<br/>Probabilities"]
    F --> G["Predicted Tags"]
```

## Data Preparation

To prepare data for the chunking task:

1. Download the CoNLL-2000 text chunking dataset from the [official source](https://www.clips.uantwerpen.be/conll2000/chunking/)
2. Place the files in the appropriate directory structure:
   ```
   $DATA_DIR/finetuning_data/chunk/train.txt
   $DATA_DIR/finetuning_data/chunk/dev.txt
   ```

Sources: [README.md:142-144]()

## Adding Custom Sequence Tagging Tasks

To implement a custom sequence tagging task:

1. Create a new class that extends `TaggingTask`
2. Implement required methods for processing data and evaluating results
3. Register it in `finetune.task_builder.py`

Example implementation structure:

```python
class MyCustomTaggingTask(TaggingTask):
    def __init__(self, config, tokenizer):
        super(MyCustomTaggingTask, self).__init__(config, tokenizer)
        self.name = "my_custom_task"
        self.data_dir = os.path.join(config.data_dir, "finetuning_data", "my_custom_task")
        # Define your tag set
        self.tags = ["O", "B-TAG1", "I-TAG1", "B-TAG2", "I-TAG2", ...]
        
    def get_examples(self, split):
        # Implement data reading logic
        
    def get_scorer(self):
        # Implement evaluation metric
```

```mermaid
flowchart TD
    A["Implement Custom<br/>TaggingTask Class"] --> B["Define Tag Set<br/>and Data Format"]
    B --> C["Implement<br/>get_examples()"]
    C --> D["Implement<br/>get_scorer()"]
    D --> E["Register Task in<br/>task_builder.py"]
    E --> F["Use with<br/>run_finetuning.py"]
```

Sources: [README.md:148-150]()

## Performance Optimization

For optimal performance when fine-tuning ELECTRA on sequence tagging tasks:

1. Use appropriate sequence length - set `max_seq_length` based on your task's typical sequence length
2. Adjust learning rate - sequence tagging often works well with learning rates between 1e-4 and 5e-5
3. Consider task-specific hyperparameters like dropout rate and batch size

You can specify these in the `hparams` argument:

```bash
python3 run_finetuning.py --data-dir $DATA_DIR --model-name electra_base --hparams '{"model_size": "base", "task_names": ["chunk"], "learning_rate": 2e-5, "max_seq_length": 128, "train_batch_size": 32}'
```

Sources: [README.md:99-107]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/modeling.py](model/modeling.py)
- [run_pretraining.py](run_pretraining.py)

</details>



This page documents the model architecture of ELECTRA (Efficiently Learning an Encoder that Classifies Token Replacements Accurately). ELECTRA is a transformer-based language model that uses a novel pre-training approach with a generator-discriminator framework for more efficient learning. For information about the pre-training process itself, see [Pre-training Pipeline](#2).

## Overview of ELECTRA Architecture

ELECTRA uses a unique pre-training approach that differs from masked language modeling methods like BERT. Instead of directly predicting masked tokens, ELECTRA trains two models simultaneously:

1. **Generator**: A masked language model that predicts masked tokens in the input
2. **Discriminator**: A model that predicts whether each token in the input was replaced by the generator or is original

```mermaid
flowchart LR
    subgraph "ELECTRA Architecture"
        A["Input Tokens"] --> B["Generator"]
        A --> D["Discriminator"]
        B -->|"Replaced Tokens"| C["Corrupted Sequence"]
        C --> D
        D -->|"Real/Fake Classification"| E["Token Classification"]
    end
```

Sources: [run_pretraining.py:36-218](), [model/modeling.py:112-296]()

## Core Transformer Architecture

ELECTRA builds upon the BERT architecture, using the same transformer encoder structure. The core architecture consists of:

```mermaid
flowchart TD
    subgraph "ELECTRA Transformer Architecture"
        A["Input Tokens"] --> B["Embedding Layer"]
        B --> C["Transformer Encoder"]
        C --> D["Output Representations"]
        
        subgraph "Embedding Layer"
            E["Token\nEmbeddings"] 
            F["Position\nEmbeddings"]
            G["Segment\nEmbeddings"]
            E & F & G --> H["Layer Normalization"]
        end
        
        subgraph "Transformer Encoder Layers 1...N"
            I["Multi-Head\nSelf Attention"]
            J["Feed Forward\nNetwork"]
            I --> K["Add & Norm"]
            K --> J
            J --> L["Add & Norm"]
        end
        
        B --- E
        C --- I
    end
```

Sources: [model/modeling.py:793-927](), [model/modeling.py:136-296]()

### BertConfig Parameters

The model architecture is configured using the `BertConfig` class, which allows for customization of various model dimensions and hyperparameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| vocab_size | Size of the vocabulary | - |
| hidden_size | Size of the hidden layers | 768 |
| num_hidden_layers | Number of transformer layers | 12 |
| num_attention_heads | Number of attention heads | 12 |
| intermediate_size | Size of feed-forward layers | 3072 |
| hidden_act | Activation function | "gelu" |
| hidden_dropout_prob | Dropout rate for hidden layers | 0.1 |
| attention_probs_dropout_prob | Dropout rate for attention probabilities | 0.1 |
| max_position_embeddings | Maximum sequence length | 512 |
| type_vocab_size | Number of segment types | 2 |
| initializer_range | Initialization range | 0.02 |

Sources: [model/modeling.py:36-86]()

## ELECTRA Generator-Discriminator Framework

The defining feature of ELECTRA is its generator-discriminator architecture for pre-training. This section details how these components are implemented and interact.

```mermaid
flowchart TD
    subgraph "PretrainingModel"
        A["Input Features"] --> B["Masked Inputs"]
        B --> C["Generator"]
        C --> D["Token Replacement"]
        D --> E["Fake Data"]
        E --> F["Discriminator"]
        F --> G["Real/Fake Classification"]
    end
    
    subgraph "Generator Options"
        H["Uniform Generator"]
        I["Small Generator"]
        J["Full-Sized Generator"]
        K["Two-Tower Generator"]
    end
    
    C --- H & I & J & K
```

Sources: [run_pretraining.py:37-162](), [run_pretraining.py:220-241]()

### Generator Architecture

ELECTRA supports multiple generator configurations:

1. **Uniform Generator**: A baseline that samples replacements uniformly from the vocabulary
2. **Small Generator**: A smaller transformer model (fewer layers, smaller hidden size)
3. **Full-Sized Generator**: Using the same size as the discriminator
4. **Two-Tower Generator**: A specialized architecture for bidirectional context modeling

The generator size is typically a fraction of the discriminator size, configured by:
- `generator_hidden_size`: Fraction of the discriminator's hidden size (default is smaller)
- `generator_layers`: Fraction of the discriminator's layers

```mermaid
flowchart LR
    subgraph "Generator Architecture Options"
        A["BertConfig"] --> B["get_generator_config()"]
        B --> C["Sized Generator"]
        D["Input Tokens"] --> E["build_transformer()"]
        E --> F["BertModel"]
        F --> G["get_masked_lm_output()"]
        G --> H["Token Predictions"]
    end
```

Sources: [run_pretraining.py:338-348](), [run_pretraining.py:80-93](), [run_pretraining.py:164-181]()

### Discriminator Architecture

The discriminator uses the full-sized BERT architecture and is trained to classify whether each token in the input sequence is original or has been replaced by the generator:

```mermaid
flowchart TD
    subgraph "Discriminator"
        A["Input with Replaced Tokens"] --> B["BERT Encoder"]
        B --> C["get_sequence_output()"]
        C --> D["Dense Layer + Activation"]
        D --> E["Token Classification Layer"]
        E --> F["Binary Classification\n(Real/Fake)"]
    end
```

Sources: [run_pretraining.py:100-108](), [run_pretraining.py:183-218]()

## Detailed Component Architecture

### Embedding Layer

ELECTRA uses the same embedding structure as BERT:

1. **Token Embeddings**: Maps input token IDs to vectors
2. **Position Embeddings**: Encodes position information
3. **Token Type (Segment) Embeddings**: Distinguishes between different segments
4. **Layer Normalization and Dropout**: Applied to the sum of the above embeddings

```mermaid
flowchart LR
    subgraph "Embedding Architecture"
        A["Input Ids"] --> B["Token Embeddings"]
        C["Position Ids"] --> D["Position Embeddings"]
        E["Segment Ids"] --> F["Segment Embeddings"]
        B & D & F --> G["Sum"]
        G --> H["Layer Normalization"]
        H --> I["Dropout"]
        I --> J["Embedding Output"]
    end
```

Sources: [model/modeling.py:186-218](), [model/modeling.py:467-560]()

### Self-Attention Mechanism

The multi-head attention mechanism is a key part of the transformer architecture:

```mermaid
flowchart TD
    subgraph "Multi-Head Attention"
        A["Input Representations"] --> B["Query Projection"]
        A --> C["Key Projection"]
        A --> D["Value Projection"]
        
        B --> E["Split into\nAttention Heads"]
        C --> F["Split into\nAttention Heads"]
        D --> G["Split into\nAttention Heads"]
        
        E & F --> H["Scaled Dot-Product\nAttention"]
        H & G --> I["Weighted Values"]
        
        I --> J["Concatenate Heads"]
        J --> K["Output Projection"]
    end
```

Sources: [model/modeling.py:597-790]()

### Transformer Block

Each transformer layer contains:

1. Multi-head self-attention
2. Feed-forward neural network with GELU activation
3. Residual connections and layer normalization

```mermaid
flowchart TD
    subgraph "Transformer Layer"
        A["Input"] --> B["Self-Attention"]
        B --> C["Add & Norm"]
        C --> D["Feed Forward"]
        D --> E["Add & Norm"]
        E --> F["Output"]
        
        A --> |"Residual Connection"| C
        C --> |"Residual Connection"| E
    end
```

Sources: [model/modeling.py:866-920]()

## Token Replacement Strategy

The ELECTRA pre-training task involves strategically replacing tokens based on the generator's predictions:

```mermaid
flowchart LR
    subgraph "Token Replacement Process"
        A["Original Sequence"] --> B["Mask Tokens"]
        B --> C["Generator Predicts\nMasked Tokens"]
        C --> D["Sample from\nGenerator Distribution"]
        D --> E["Replace Masked Tokens\nwith Samples"]
        E --> F["Corrupted Sequence"]
    end
```

Sources: [run_pretraining.py:220-241]()

The key methods involved in token replacement are:
- `_get_fake_data()`: Creates corrupted input by sampling from the generator's output distribution
- `scatter_update()`: Replaces tokens at masked positions with sampled tokens
- `sample_from_softmax()`: Samples tokens from the generator's probability distribution

## Pre-training Objectives

ELECTRA supports multiple pre-training objectives:

1. **ELECTRA Objective**: The discriminator predicts which tokens were replaced by the generator
2. **MLM Objective**: Standard masked language modeling like BERT
3. **Electric Objective**: A variant that incorporates additional log-probabilities from the cloze model

```mermaid
flowchart TD
    subgraph "Pre-training Objectives"
        A["Inputs"] --> B["ELECTRA"]
        A --> C["MLM"]
        A --> D["Electric"]
        
        B --> E["Generator Loss\n(MLM on masked tokens)"]
        B --> F["Discriminator Loss\n(Binary classification)"]
        
        C --> G["MLM Loss\n(Token prediction)"]
        
        D --> H["Electric Loss\n(Incorporating log q)"]
    end
```

Sources: [run_pretraining.py:96-108](), [run_pretraining.py:183-202]()

## Model Variants and Sizes

ELECTRA comes in several pre-configured sizes:

| Model Size | Hidden Size | Layers | Heads | Parameters |
|------------|-------------|--------|-------|------------|
| ELECTRA-Small | 256 | 12 | 4 | ~14M |
| ELECTRA-Base | 768 | 12 | 12 | ~110M |
| ELECTRA-Large | 1024 | 24 | 16 | ~335M |

Generator sizes are typically reduced:
- Generator hidden size: usually 1/3 or 1/4 of the discriminator
- Generator layers: usually 1/2 of the discriminator

Sources: [run_pretraining.py:42-49](), [run_pretraining.py:338-348]()

## Implementation Details

The implementation uses TensorFlow and follows a modular design pattern:

```mermaid
flowchart TD
    subgraph "Key Classes"
        A["BertConfig"] --> B["BertModel"]
        C["PretrainingModel"] --> D["_get_masked_lm_output()"]
        C --> E["_get_discriminator_output()"]
        C --> F["_get_fake_data()"]
        G["build_transformer()"] --> B
    end
```

Key implementation details:
- The model implementation is located primarily in `model/modeling.py` and `run_pretraining.py`
- ELECTRA uses the same transformer encoder as BERT with some additional features
- The generator and discriminator share the same model class (`BertModel`) but can have different configurations
- For efficiency, the generator is typically smaller than the discriminator

Sources: [model/modeling.py:112-296](), [run_pretraining.py:37-162]()

## Summary

ELECTRA's architecture builds on the BERT transformer encoder but introduces a novel generator-discriminator framework that enables more efficient pre-training. The key innovation is replacing the traditional masked language modeling objective with a replaced token detection task, where:

1. A generator model predicts masked tokens (similar to BERT)
2. A discriminator model learns to distinguish between original tokens and generator-replaced ones

This approach provides a learning signal for all tokens in the input, not just the masked ones, making pre-training more efficient and leading to better performance downstream, especially with limited compute resources.

---

# Page: BERT Model Components

# BERT Model Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/modeling.py](model/modeling.py)

</details>



This document explains the underlying BERT architecture components used within the ELECTRA framework. ELECTRA uses BERT's transformer encoder architecture as its foundation, with some specific extensions added for the ELECTRA pre-training approach. For information about ELECTRA-specific extensions to the BERT architecture, see [ELECTRA-specific Extensions](#4.2).

## Overview of BERT in ELECTRA

The ELECTRA repository implements BERT's transformer architecture as the backbone for both the generator and discriminator models in the ELECTRA approach. While the training algorithm differs from BERT's masked language modeling (MLM), the underlying transformer model architecture remains largely the same.

```mermaid
flowchart TD
    A["Input Tokens"] --> B["Embedding Layer"]
    B --> C["Transformer Encoder Stack"]
    C --> D["Output Representations"]
    
    subgraph "Embedding Components"
        B1["Token Embeddings"] --> B
        B2["Position Embeddings"] --> B
        B3["Token Type Embeddings"] --> B
    end
    
    subgraph "Transformer Layer (x N)"
        C1["Multi-Head Attention"] --> C2["Feed-Forward Network"]
        C1 --> C3["Layer Normalization + Residual Connection"]
        C2 --> C4["Layer Normalization + Residual Connection"]
    end
    
    C1 -.-> C
    C2 -.-> C
    C3 -.-> C
    C4 -.-> C
```

Sources: [model/modeling.py:112-295]()

## Configuration System

The `BertConfig` class defines the model architecture parameters used by both the generator and discriminator models in ELECTRA.

### Key Configuration Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `vocab_size` | Size of vocabulary | Required |
| `hidden_size` | Size of encoder layers and pooler layer | 768 |
| `num_hidden_layers` | Number of transformer layers | 12 |
| `num_attention_heads` | Number of attention heads | 12 |
| `intermediate_size` | Size of feed-forward layer | 3072 |
| `hidden_act` | Activation function | "gelu" |
| `hidden_dropout_prob` | Dropout for dense layers | 0.1 |
| `attention_probs_dropout_prob` | Dropout for attention probs | 0.1 |
| `max_position_embeddings` | Maximum sequence length | 512 |
| `type_vocab_size` | Vocabulary size for token types | 2 |
| `initializer_range` | Initialization range | 0.02 |

```mermaid
classDiagram
    class BertConfig {
        +vocab_size
        +hidden_size
        +num_hidden_layers
        +num_attention_heads
        +intermediate_size
        +hidden_act
        +hidden_dropout_prob
        +attention_probs_dropout_prob
        +max_position_embeddings
        +type_vocab_size
        +initializer_range
        +from_dict()
        +from_json_file()
        +to_dict()
        +to_json_string()
    }
```

Sources: [model/modeling.py:36-109]()

## BERT Model Architecture

The `BertModel` class implements the core BERT architecture used by both the generator and discriminator in ELECTRA.

### Initialization and Input Processing

The model takes the following inputs:
- `input_ids`: Token IDs from the vocabulary
- `input_mask`: Mask indicating which tokens are real vs. padding
- `token_type_ids`: IDs indicating which segment each token belongs to

Optional parameters allow for customization of embeddings and model behavior.

```mermaid
flowchart LR
    A["BertModel Input"] --> B["input_ids"]
    A --> C["input_mask (optional)"]
    A --> D["token_type_ids"]
    
    B --> E["embedding_lookup"]
    E --> F["Token Embeddings"]
    F --> G["embedding_postprocessor"]
    D --> G
    G --> H["Final Embedding Output"]
    H --> I["Transformer Encoder"]
    I --> J["Sequence Output"]
    J --> K["Pooled Output (First Token)"]
```

Sources: [model/modeling.py:137-170](), [model/modeling.py:185-222]()

### Embedding Layer Components

The embedding layer consists of three components that are summed together:

1. **Token Embeddings**: Maps token IDs to vectors
2. **Position Embeddings**: Adds positional information 
3. **Token Type Embeddings**: Distinguishes different segments

```mermaid
flowchart TD
    A["Input IDs"] --> B["Token Embeddings"]
    C["Position Indices"] --> D["Position Embeddings"]
    E["Token Type IDs"] --> F["Token Type Embeddings"]
    
    B --> G["Sum"]
    D --> G
    F --> G
    
    G --> H["Layer Normalization"]
    H --> I["Dropout"]
    I --> J["Final Embedding Output"]
```

Sources: [model/modeling.py:193-218](), [model/modeling.py:467-560]()

### Transformer Encoder Architecture

The transformer encoder consists of multiple layers, each containing:

1. **Multi-head Self-attention**: Allows the model to focus on different parts of the input
2. **Feed-forward Network**: Processes the attention outputs
3. **Layer Normalization and Residual Connections**: Stabilizes training and helps gradient flow

```mermaid
flowchart TD
    A["Layer Input"] --> B["Multi-Head Attention"]
    B --> C["Dropout"]
    A --> D["Residual Connection"]
    C --> D
    D --> E["Layer Normalization"]
    
    E --> F["Feed-Forward Network"]
    F --> G["Dropout"]
    E --> H["Residual Connection"]
    G --> H
    H --> I["Layer Normalization"]
    I --> J["Layer Output"]
```

Sources: [model/modeling.py:793-927]()

## Multi-Head Attention Mechanism

The multi-head attention mechanism is a key component of the transformer architecture. It maps query, key, and value vectors to produce attention-weighted outputs.

```mermaid
flowchart TD
    A["Input Tensor"] --> B["Query Projection"]
    A --> C["Key Projection"]
    A --> D["Value Projection"]
    
    B --> E["Split into Heads"]
    C --> F["Split into Heads"]
    D --> G["Split into Heads"]
    
    E --> H["Scaled Dot-Product\nAttention"]
    F --> H
    G --> I["Value Vectors"]
    H --> J["Attention Weights"]
    J --> K["Weighted Sum"]
    I --> K
    
    K --> L["Concatenate Heads"]
    L --> M["Output Projection"]
    M --> N["Attention Output"]
```

Sources: [model/modeling.py:597-790]()

### Attention Calculation Details

The attention mechanism computes attention scores between query and key vectors, applies a scaling factor and mask, normalizes with softmax, and computes weighted sums of value vectors.

```mermaid
flowchart LR
    A["Query"] --> B["Matrix Multiply"]
    C["Key (Transposed)"] --> B
    B --> D["Scale (1/sqrt(dk))"]
    D --> E["Add Mask (optional)"]
    E --> F["Softmax"]
    F --> G["Dropout"]
    G --> H["Attention Weights"]
    H --> I["Matrix Multiply"]
    J["Value"] --> I
    I --> K["Context Vectors"]
```

Sources: [model/modeling.py:738-774]()

## Activation Functions

BERT primarily uses the GELU (Gaussian Error Linear Unit) activation function, a smoother alternative to ReLU.

| Activation | Implementation | Usage |
|------------|----------------|-------|
| GELU | `gelu()` | Default for all transformer layers |
| ReLU | `tf.nn.relu` | Optional alternative |
| Tanh | `tf.tanh` | Optional alternative |
| Linear | `None` | No activation (identity function) |

Sources: [model/modeling.py:298-348]()

## Utility Functions for Tensor Manipulation

Several utility functions are implemented to handle tensor transformations:

- `get_shape_list`: Extracts static and dynamic dimensions
- `reshape_to_matrix`: Reshapes tensor to 2D for processing
- `reshape_from_matrix`: Reshapes back to original dimensions
- `assert_rank`: Validates tensor rank

These functions help optimize operations for TPU compatibility and handle both static and dynamic tensor shapes.

Sources: [model/modeling.py:930-1029]()

## Integration with ELECTRA Framework

ELECTRA uses two BERT models:

1. **Generator**: Uses BERT to predict replacements for masked tokens
2. **Discriminator**: Uses BERT to classify original vs. replaced tokens

```mermaid
flowchart TD
    A["Input Text with Masks"] --> B["Generator (BERT Model)"]
    B --> C["Token Replacements"]
    C --> D["Replaced Text"]
    D --> E["Discriminator (BERT Model)"]
    E --> F["Real/Fake Classifications"]
```

Sources: [model/modeling.py:112-136]()

## BertModel Outputs and Access Methods

The `BertModel` class provides several methods to access different components of the model:

| Method | Description | Return Shape |
|--------|-------------|--------------|
| `get_pooled_output()` | Returns pooled output from first token | `[batch_size, hidden_size]` |
| `get_sequence_output()` | Returns final hidden state for all tokens | `[batch_size, seq_length, hidden_size]` |
| `get_all_encoder_layers()` | Returns outputs from all layers | `[n_layers, batch_size, seq_length, hidden_size]` |
| `get_embedding_output()` | Returns output of embedding layer | `[batch_size, seq_length, hidden_size]` |
| `get_embedding_table()` | Returns word embedding table | `[vocab_size, embedding_size]` |

Sources: [model/modeling.py:268-295]()

---

# Page: ELECTRA-specific Extensions

# ELECTRA-specific Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/modeling.py](model/modeling.py)
- [run_pretraining.py](run_pretraining.py)

</details>



This document details the architectural extensions and special features that differentiate ELECTRA (Efficiently Learning an Encoder that Classifies Token Replacements Accurately) from standard BERT models. For background on the basic BERT architecture that ELECTRA builds upon, see [BERT Model Components](#4.1).

## Generator-Discriminator Framework

The core innovation in ELECTRA is its generator-discriminator framework for pre-training language models. Unlike BERT's masked language modeling (MLM) approach where models only learn from 15% of masked tokens, ELECTRA learns from all tokens in the input by training a discriminator to detect which tokens have been replaced by a generator.

```mermaid
flowchart LR
    subgraph "ELECTRA Pre-training Framework"
        A["Input Sequence"] --> B["Mask Tokens"]
        B --> C["Masked Sequence"]
        C --> D["Generator\n(Small Transformer)"]
        D --> E["Token Replacements"]
        E --> F["Replaced Sequence"]
        F --> G["Discriminator\n(Full-sized Transformer)"]
        G --> H["Token Classification:\nOriginal or Replaced"]
    end
    
    I["Discriminator Loss"] --> G
    D --> J["Generator Loss"]
```

The pre-training process works as follows:

1. Input tokens are randomly masked (typically 15% of tokens)
2. The generator predicts replacements for masked tokens
3. Original tokens are replaced with generator predictions to create "fake data"
4. The discriminator learns to classify which tokens are original vs. replaced
5. Both models are trained jointly with their respective losses

This approach provides a more efficient training signal by learning from all input tokens rather than just the masked tokens.

Sources: [run_pretraining.py:37-162](), [run_pretraining.py:220-241]()

## Generator Architecture Options

ELECTRA provides several options for configuring the generator component, allowing for different trade-offs between computation cost and model quality.

```mermaid
flowchart TD
    A["Generator Options"]
    
    B["Uniform Generator"] 
    C["Small Generator"]
    D["Full-sized Generator"]
    E["Two-Tower Generator"]
    
    A --> B & C & D & E
    
    subgraph "Configuration Parameters"
        F["generator_hidden_size"]
        G["generator_layers"]
        H["untied_generator"]
        I["untied_generator_embeddings"]
        J["two_tower_generator"]
    end
    
    C -.-> F & G & H & I
    E -.-> J & H & I
```

The main generator options include:

| Generator Type | Description | Configuration Parameters |
|----------------|-------------|--------------------------|
| Uniform Generator | Simplest approach that samples replacements randomly from vocabulary | `uniform_generator=True` |
| Small Generator | Reduced-size transformer with fewer layers and smaller hidden dimension | `generator_hidden_size`, `generator_layers` |
| Full-sized Generator | Same architecture as the discriminator (similar to BERT) | Used when `untied_generator=False` |
| Two-Tower Generator | Special architecture with left-to-right and right-to-left components | `two_tower_generator=True` |

The small generator is particularly important as it reduces the computational cost while maintaining effectiveness:

```python
gen_config.hidden_size = int(round(bert_config.hidden_size * config.generator_hidden_size))
gen_config.num_hidden_layers = int(round(bert_config.num_hidden_layers * config.generator_layers))
```

The generator can use either tied or untied weights with the discriminator, controlled by the `untied_generator` parameter.

Sources: [run_pretraining.py:56-93](), [run_pretraining.py:338-347]()

## Token Replacement Strategy

A critical part of ELECTRA is how it generates and uses token replacements for training the discriminator.

```mermaid
flowchart TD
    A["Masked Token Positions"] --> B["Generator Predictions"]
    B --> C["Sample from Softmax"]
    C --> D["Create Fake Sequence"]
    D --> E["Determine Token Labels"]
    E --> F["Train Discriminator"]
    
    subgraph "Configuration Options"
        G["temperature"]
        H["disallow_correct"]
        I["electric_objective"]
    end
    
    C -.-> G & H
    E -.-> I
```

Key aspects of the token replacement strategy:

1. **Sampling**: Instead of taking the most likely token from the generator, ELECTRA samples from the distribution to create diverse replacements:
   ```python
   sampled_tokens = tf.stop_gradient(pretrain_helpers.sample_from_softmax(
       mlm_logits / self._config.temperature, disallow=disallow))
   ```

2. **Fake Data Creation**: The sampled tokens replace the masked positions in the original sequence:
   ```python
   updated_input_ids, masked = pretrain_helpers.scatter_update(
       inputs.input_ids, sampled_tokids, inputs.masked_lm_positions)
   ```

3. **Label Determination**: For the standard ELECTRA objective, labels indicate tokens that have been replaced AND are different from the original:
   ```python
   labels = masked * (1 - tf.cast(tf.equal(updated_input_ids, inputs.input_ids), tf.int32))
   ```

This ensures the discriminator learns to identify tokens that have been replaced with different values, ignoring correctly predicted replacements.

Sources: [run_pretraining.py:220-241]()

## Training Objectives

ELECTRA supports multiple training objectives that provide different learning signals.

```mermaid
flowchart TD
    A["ELECTRA Training Objectives"]
    
    B["ELECTRA Objective\n(Replaced Token Detection)"]
    C["ELECTRIC Objective\n(with Contrastive Energy)"]
    D["MLM Objective\n(BERT-style)"]
    
    A --> B & C & D
    
    B --> E["Binary Classification Loss"]
    C --> F["Binary Classification + Log Probability"]
    D --> G["Standard MLM Loss"]
    
    subgraph "Loss Weighting"
        H["gen_weight"]
        I["disc_weight"]
    end
    
    E & F -.-> I
    G -.-> H
```

### ELECTRA Objective

The standard ELECTRA objective trains the discriminator to classify tokens as original or replaced:

```python
logits = tf.squeeze(tf.layers.dense(hidden, units=1), -1)
losses = tf.nn.sigmoid_cross_entropy_with_logits(
    logits=logits, labels=labelsf) * weights
```

### ELECTRIC Objective

An extension that incorporates the generator's log probabilities into the discriminator:

```python
log_q = tf.reduce_sum(
    tf.nn.log_softmax(cloze_output.logits) * tf.one_hot(
        inputs.input_ids, depth=self._bert_config.vocab_size,
        dtype=tf.float32), -1)
log_q = tf.stop_gradient(log_q)
logits += log_q
logits += tf.log(self._config.mask_prob / (1 - self._config.mask_prob))
```

This adds a contrastive energy term that improves performance in some settings.

The total loss combines both generator and discriminator losses with configurable weights:

```python
self.total_loss = config.gen_weight * (
    cloze_output.loss if config.two_tower_generator else mlm_output.loss)
self.total_loss += config.disc_weight * disc_output.loss
```

Sources: [run_pretraining.py:183-218](), [run_pretraining.py:96-108]()

## Two-Tower Generator Architecture

For the ELECTRIC objective, ELECTRA implements a specialized two-tower generator architecture that combines left-to-right and right-to-left language modeling.

```mermaid
flowchart TD
    A["Input Sequence"] --> B["Left-to-Right Transformer"]
    A --> C["Right-to-Left Transformer"]
    B --> D["LTR Representations"]
    C --> E["RTL Representations"]
    D --> F["Shift Right (-1)"]
    E --> G["Shift Left (+1)"]
    F & G --> H["Concatenate"]
    H --> I["Token Predictions"]
    
    subgraph "BertModel Parameters"
        J["ltr=True"]
        K["rtl=True"]
    end
    
    B -.-> J
    C -.-> K
```

The two-tower architecture:

1. Processes the input with two separate transformers, one left-to-right and one right-to-left
2. Shifts the representations by one position in opposite directions
3. Concatenates the shifted representations
4. Uses this combined representation to predict tokens

This enables the model to capture bidirectional context for token prediction while maintaining the causal structure needed for autoregressive language modeling.

The implementation creates two separate `BertModel` instances with special directional parameters:

```python
ltr = build_transformer(
    config, inputs, is_training, bert_config,
    untied_embeddings=config.untied_generator_embeddings,
    embedding_size=(None if config.untied_generator_embeddings
                    else embedding_size),
    scope="generator_ltr", ltr=True)
rtl = build_transformer(
    config, inputs, is_training, bert_config,
    untied_embeddings=config.untied_generator_embeddings,
    embedding_size=(None if config.untied_generator_embeddings
                    else embedding_size),
    scope="generator_rtl", rtl=True)
```

Sources: [run_pretraining.py:288-315](), [model/modeling.py:237-245]()

## Directional Attention Masks

ELECTRA extends BERT's attention mechanism to support directional (causal) attention for left-to-right or right-to-left language modeling. This is particularly important for the two-tower generator.

```mermaid
flowchart LR
    A["Standard Attention Mask"] --> B["Apply Causal Masking"]
    
    subgraph "Causal Mask Types"
        C["Left-to-Right\n(Lower Triangular)"]
        D["Right-to-Left\n(Upper Triangular)"]
    end
    
    B --> C
    B --> D
    
    C --> E["Prevents Attending to Future Tokens"]
    D --> F["Prevents Attending to Past Tokens"]
```

The implementation adds triangular masks to the attention scores:

```python
if ltr or rtl:
  causal_mask = tf.ones((seq_length, seq_length))
  if ltr:
    causal_mask = tf.matrix_band_part(causal_mask, -1, 0)  # Lower triangular
  else:
    causal_mask = tf.matrix_band_part(causal_mask, 0, -1)  # Upper triangular
  attention_mask *= tf.expand_dims(causal_mask, 0)
```

This ensures that tokens only attend to appropriate context (previous tokens for LTR, future tokens for RTL), enabling proper autoregressive behavior.

Sources: [model/modeling.py:237-245]()

## Integration with BERT Architecture

While ELECTRA introduces several extensions, it remains compatible with the core BERT architecture, allowing it to leverage existing BERT components and weights.

```mermaid
flowchart TD
    A["BERT Components"] --> B["ELECTRA Extensions"]
    
    subgraph "BERT Components"
        C["BertModel"]
        D["Transformer Layers"]
        E["Embedding Layers"]
        F["Attention Mechanism"]
    end
    
    subgraph "ELECTRA Extensions"
        G["Generator-Discriminator Framework"]
        H["Replaced Token Detection"]
        I["Directional Attention"]
        J["Two-Tower Architecture"]
        K["Electric Objective"]
    end
    
    C --> G
    D --> H
    F --> I
    I --> J
    J --> K
```

ELECTRA uses the same underlying `BertModel` class for both generator and discriminator components, with configuration parameters to control their relative sizes and behavior:

```python
class BertModel(object):
  """BERT model. Although the training algorithm is different, the transformer
  model for ELECTRA is the same as BERT's.
  """
```

The extensions are implemented as wrappers or additional parameters to the BERT architecture rather than modifying its core components, making ELECTRA a direct extension of BERT rather than a completely new architecture.

Sources: [model/modeling.py:112-135](), [run_pretraining.py:318-330]()

## Performance Optimization

ELECTRA includes several optimizations to improve training efficiency and model performance.

| Optimization | Description | Implementation |
|--------------|-------------|----------------|
| Small Generator | Reduces compute by using a smaller generator network | `generator_hidden_size`, `generator_layers` |
| Untied Embeddings | Optional separate embeddings for generator and discriminator | `untied_generator_embeddings` |
| Temperature Sampling | Controls diversity of generator replacements | `temperature` parameter |
| Disallowing Correct Predictions | Option to prevent generator from producing the original token | `disallow_correct` parameter |
| Weight Sharing | Optional parameter sharing between generator and discriminator | `untied_generator` parameter |

These optimizations provide flexibility in balancing computation cost against model quality, making ELECTRA more efficient than traditional masked language modeling approaches.

Sources: [run_pretraining.py:56-93](), [run_pretraining.py:220-241]()

## Summary

ELECTRA extends the BERT architecture with several key innovations:

1. A generator-discriminator framework for more efficient pre-training
2. Multiple generator configurations for different compute/quality trade-offs
3. Novel training objectives including the standard ELECTRA objective and ELECTRIC objective
4. Support for directional attention and specialized architectures like the two-tower generator
5. Various optimizations to improve training efficiency and performance

These extensions enable ELECTRA to achieve better performance than BERT with less compute, maintaining the same underlying transformer architecture while introducing a more efficient pre-training approach.

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [build_pretraining_dataset.py](build_pretraining_dataset.py)
- [run_pretraining.py](run_pretraining.py)

</details>



This page covers advanced usage scenarios and optimization techniques for the ELECTRA repository. It focuses on features that enable scalable training and improved performance, including parallel processing for data preparation and TPU integration for efficient model training. For information about the basic pre-training pipeline, see [Pre-training Pipeline](#2), and for basic fine-tuning, see [Fine-tuning Pipeline](#3).

## 5.1 Parallel Processing

ELECTRA implements a robust parallel processing system for efficient data preparation, which is a critical component when dealing with large text corpora. The parallel processing architecture enables significant speedups when preparing pre-training datasets.

### Architecture

```mermaid
flowchart TD
    A["Raw Text Files"] --> B["Main Process\n(build_pretraining_dataset.py)"]
    B --> C["Parallel Job Distribution"]
    
    C --> |"job_id=0"| D["Process 0"]
    C --> |"job_id=1"| E["Process 1"]
    C --> |"job_id=n-1"| F["Process n-1"]
    
    D --> G["ExampleWriter 0"]
    E --> H["ExampleWriter 1"]
    F --> I["ExampleWriter n-1"]
    
    G --> J["TFRecord 0, n, 2n, ..."]
    H --> K["TFRecord 1, n+1, 2n+1, ..."]
    I --> L["TFRecord n-1, 2n-1, 3n-1, ..."]
    
    J --> M["Final TFRecord Dataset"]
    K --> M
    L --> M
```

Sources: [build_pretraining_dataset.py:18-240]()

### Implementation Details

The parallel processing system is primarily implemented in `build_pretraining_dataset.py`. It distributes the workload of converting raw text files into TFRecord examples across multiple processes. Each process is responsible for:

1. Processing a subset of input files
2. Tokenizing text
3. Creating examples with appropriate masking
4. Writing output to TFRecord files

The core components involved are:

1. **ExampleBuilder** - Creates pre-training examples from tokenized text
2. **ExampleWriter** - Handles writing examples to TFRecord files
3. **Multiprocessing Manager** - Distributes workload across processes

#### Process Distribution Logic

The file distribution logic ensures each process gets a roughly equal share of the work:

```mermaid
flowchart TD
    A["Input Files List"] --> B["Sort Files"]
    B --> C["Distribute Files to Processes"]
    C --> D["Process 0\nFiles where i % num_processes = 0"]
    C --> E["Process 1\nFiles where i % num_processes = 1"]
    C --> F["Process N\nFiles where i % num_processes = N"]
    G["TFRecord Files"] --> H["Distribution Logic\ni % num_processes = job_id"]
    H --> I["Writer 0\nwrites files 0, N, 2N..."]
    H --> J["Writer 1\nwrites files 1, N+1, 2N+1..."]
    H --> K["Writer N\nwrites files N-1, 2N-1..."]
```

Sources: [build_pretraining_dataset.py:160-194](), [build_pretraining_dataset.py:229-240]()

### Configuration and Best Practices

The parallel processing system is configured through command-line arguments:

- `--num-processes`: Controls the number of parallel processes (default: 1)
- `--corpus-dir`: Directory containing the input text files
- `--output-dir`: Where to write the TFRecord files

Setting the optimal number of processes depends on:
- Number of CPU cores available
- I/O capabilities of the system
- Size of the corpus

For large datasets, using multiple processes can dramatically reduce processing time. However, there can be diminishing returns if:
- I/O becomes a bottleneck
- Too many processes compete for the same resources

Best practices:
- Set the number of processes to match the number of available CPU cores
- Ensure the storage system can handle parallel writes
- For very large corpora, consider processing in batches

Sources: [build_pretraining_dataset.py:197-227]()

## 5.2 TPU Integration

ELECTRA fully supports training on Google's Tensor Processing Units (TPUs), which can significantly speed up training compared to GPUs. The codebase includes comprehensive TPU integration for both pre-training and fine-tuning.

### TPU Configuration Architecture

```mermaid
flowchart TD
    A["PretrainingConfig or FinetuningConfig"] --> B["TPU Configuration"]
    
    B --> C["TPU Cluster Resolver"]
    B --> D["TPU Config"]
    B --> E["RunConfig"]
    
    C --> |"tpu_name\ntpu_zone\ngcp_project"| F["TPU Hardware"]
    D --> |"iterations_per_loop\nnum_tpu_cores"| G["TPU Execution"]
    E --> |"save_checkpoints_steps\nkeep_checkpoint_max"| H["Checkpointing"]
    
    F --> I["TPUEstimator"]
    G --> I
    H --> I
    
    I --> J["Pre-training/Fine-tuning Job"]
```

Sources: [run_pretraining.py:391-436]()

### Implementation Details

The TPU integration is primarily handled in `run_pretraining.py` through the TensorFlow Estimator API. Key components include:

1. **TPU Cluster Resolver**: Connects to the TPU hardware
2. **TPU Config**: Controls TPU-specific execution parameters
3. **TPU Estimator**: Manages the training process on TPUs

#### TPU-specific Optimizations

The codebase incorporates several TPU-specific optimizations:

1. **Batch Size Management**: TPUs perform best with large batch sizes
2. **Iterations Per Loop**: Controls how many training steps execute before returning to the host
3. **Use of One-hot Embeddings**: Optimized for TPU memory layout
4. **Custom Optimization**: The `optimization.py` module contains TPU-specific learning rate schedules

```mermaid
flowchart TD
    A["Model Function"] --> B["PretrainingModel"]
    B --> C["Optimization Strategy"]
    
    C --> |"TPU=True"| D["TPU-optimized Training"]
    C --> |"TPU=False"| E["GPU/CPU Training"]
    
    D --> F["One-hot Embeddings"]
    D --> G["TPUEstimatorSpec"]
    D --> H["TPU-optimized Optimizer"]
    
    G --> I["ETAHook for Progress Tracking"]
    G --> J["TPU Evaluation Metrics"]
    
    subgraph "TPU Hardware Execution"
        K["TPU Pods"]
        L["Sharded Computation"]
        M["Host Memory Management"]
    end
    
    H --> K
    J --> L
    I --> M
```

Sources: [run_pretraining.py:351-389]()

### Configuration Parameters

Key TPU configuration parameters in the `PretrainingConfig` include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `use_tpu` | Whether to use TPU for training | `False` |
| `tpu_name` | Name of the TPU device | `None` |
| `tpu_zone` | GCP zone where TPU is located | `None` |
| `gcp_project` | GCP project containing the TPU | `None` |
| `num_tpu_cores` | Number of TPU cores to use | `8` |
| `iterations_per_loop` | Number of steps per TPU execution | `1000` |

Sources: [run_pretraining.py:402-416]()

### Best Practices for TPU Training

1. **Batch Size Selection**:
   - Use large batch sizes (typically 128 or 256 per TPU core)
   - Scale learning rate proportionally with batch size

2. **Performance Monitoring**:
   - Use the ETAHook to track training progress
   - Monitor TPU utilization to identify bottlenecks

3. **Memory Management**:
   - Be mindful of model size limitations
   - For very large models, consider model parallelism

4. **Checkpointing Strategy**:
   - Save checkpoints less frequently to reduce I/O overhead
   - Use `keep_checkpoint_max` to manage storage usage

Sources: [run_pretraining.py:367-375](), [README.md:401-416]()

## 5.3 Advanced Model Configurations

ELECTRA supports a variety of advanced model configurations beyond the standard setups described in the basic documentation.

### Generator-Discriminator Size Ratios

ELECTRA uses a generator-discriminator architecture where you can control the relative size of each component:

```mermaid
flowchart TD
    A["PretrainingConfig"] --> B["Generator Config"]
    A --> C["Discriminator Config (BERT Config)"]
    
    B --> |"generator_hidden_size\n(relative to discriminator)"| D["Generator Model"]
    B --> |"generator_layers\n(relative to discriminator)"| D
    
    C --> E["Discriminator Model"]
    
    D --> |"Replaced Token\nPredictions"| F["Token Replacement"]
    F --> E
    E --> G["Real/Fake Classification"]
    
    subgraph "Size Variations"
        H["Small Generator\n(0.25-0.5x discriminator)"]
        I["Equal Size\n(1.0x discriminator)"]
        J["Tied Generator\n(shared weights)"]
    end
```

Sources: [run_pretraining.py:338-348]()

### Advanced Configuration Parameters

| Category | Parameter | Description |
|----------|-----------|-------------|
| **Generator Config** | `generator_hidden_size` | Size ratio of generator to discriminator (e.g., 0.25) |
| | `generator_layers` | Layer ratio of generator to discriminator (e.g., 0.5) |
| | `untied_generator` | Whether generator and discriminator have separate weights |
| | `untied_generator_embeddings` | Whether generator has its own embedding table |
| | `two_tower_generator` | Use a bidirectional "two-tower" generator (for Electric) |
| **Training Objectives** | `electra_objective` | Use the ELECTRA (discriminative) objective |
| | `electric_objective` | Use the Electric energy-based model objective |
| | `uniform_generator` | Use a simple uniform distribution for fake tokens |
| **Optimization** | `lr_decay_power` | Power for polynomial learning rate decay |
| | `weight_decay_rate` | L2 weight decay rate |
| | `num_warmup_steps` | Steps for learning rate warmup |

Sources: [run_pretraining.py:37-162]()

### Two-Tower Generator Architecture (Electric)

ELECTRA supports an advanced "two-tower" generator architecture used in the Electric model:

```mermaid
flowchart TD
    A["Input Text"] --> B["Input Embeddings"]
    
    B --> C["Left-to-Right Tower"]
    B --> D["Right-to-Left Tower"]
    
    C --> |"Transformer Layers\n(Forward Direction)"| E["LTR Representations"]
    D --> |"Transformer Layers\n(Backward Direction)"| F["RTL Representations"]
    
    E --> |"roll(-1)"| G["Shifted LTR Repr."]
    F --> |"roll(1)"| H["Shifted RTL Repr."]
    
    G --> I["Concatenated Representations"]
    H --> I
    
    I --> J["Token Predictions"]
```

Sources: [run_pretraining.py:288-316](), [run_pretraining.py:333-336]()

## 5.4 Advanced Training and Debugging Features

ELECTRA includes several advanced features for training and debugging that can be helpful for researchers and practitioners working with complex models.

### Debugging Model Training

The repository includes specific tools for debugging model training:

1. **Debug Mode**: Quickly train tiny models for verification
   ```python
   # Enable debug mode with small model
   --hparams '{"debug": true}'
   ```

2. **Single-step Training**: For inspecting model behavior
   ```mermaid
   flowchart TD
       A["train_one_step()"] --> B["Create Input Function"]
       B --> C["Build PretrainingModel"]
       C --> D["Run Single Training Step"]
       D --> E["Output Loss Value"]
   ```

3. **Evaluation Without Training**: Assess a pre-trained model
   ```python
   # Evaluate without training
   --hparams '{"do_train": false, "do_eval": true}'
   ```

Sources: [run_pretraining.py:439-447](), [README.md:85-90]()

### Performance Monitoring and Analysis

The codebase includes built-in performance monitoring capabilities:

1. **ETAHook**: Provides estimated time of completion for training
2. **Comprehensive Metrics**: Tracks multiple model performance indicators
   - Generator/discriminator accuracy
   - Per-token metrics
   - Loss breakdowns

```mermaid
flowchart TD
    A["Training/Evaluation Loop"] --> B["ETAHook"]
    B --> C["Progress Tracking"]
    B --> D["Time Estimation"]
    
    E["Metric Computation"] --> F["Masked LM Accuracy"]
    E --> G["Token Detection Metrics"]
    E --> H["Generator Metrics"]
    G --> I["Discriminator AUC"]
    G --> J["Discriminator Precision"]
    G --> K["Discriminator Recall"]
    
    L["Result Storage"] --> M["TensorBoard"]
    L --> N["JSON Results File"]
```

Sources: [run_pretraining.py:131-162](), [run_pretraining.py:367-386]()

## 5.5 Memory Optimization Techniques

Training large language models like ELECTRA can be memory-intensive. The codebase includes several techniques to optimize memory usage:

### Gradient Accumulation Strategy

For large models on limited hardware, gradient accumulation allows effective training with larger batch sizes than would fit in memory:

```mermaid
flowchart TD
    A["Model Forward Pass\n(Small Batch)"] --> B["Compute Gradients"]
    B --> C["Accumulate Gradients\nacross Micro-batches"]
    C --> |"N micro-batches\ncompleted"| D["Apply Accumulated\nGradients"]
    D --> E["Reset Gradient\nAccumulator"]
    E --> A
```

### Mixed Precision Training

The codebase can be adapted to use mixed precision training (FP16/BF16) to reduce memory usage and potentially increase training speed:

| Precision Type | Memory Usage | Speed Impact | Numerical Stability |
|----------------|--------------|--------------|---------------------|
| FP32 (default) | Higher | Baseline | High |
| BF16 (TPUs) | ~50% reduction | Faster | Moderate |
| FP16 (GPUs) | ~50% reduction | Faster | Requires scaling |

Sources: [README.md:76-83]()

## Conclusion

This page covered advanced usage scenarios and optimization techniques for the ELECTRA repository, focusing on parallel processing for data preparation, TPU integration, and various advanced configurations. These features enable efficient training of ELECTRA models at scale, from single-GPU setups to large TPU pods.

For specific implementation details, refer to the source files, particularly:
- [build_pretraining_dataset.py]() for parallel processing
- [run_pretraining.py]() for TPU integration and model configuration
- [README.md]() for additional usage guidelines

---

# Page: Parallel Processing

# Parallel Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_openwebtext_pretraining_dataset.py](build_openwebtext_pretraining_dataset.py)
- [build_pretraining_dataset.py](build_pretraining_dataset.py)

</details>



## Purpose

This document explains how the ELECTRA codebase implements parallel processing to efficiently preprocess large text corpora for pretraining. Parallel processing significantly reduces the time required to convert raw text into TFRecord files by distributing the workload across multiple CPU cores. For information about the actual preprocessing pipeline, see [Data Preparation](#2.1).

## Overview

The ELECTRA preprocessing pipeline supports parallel execution through Python's multiprocessing module. This allows the system to process multiple files simultaneously, leveraging multi-core systems to speed up dataset creation. Parallel processing is implemented in both standard text preprocessing ([build_pretraining_dataset.py]()) and OpenWebText corpus processing ([build_openwebtext_pretraining_dataset.py]()).

```mermaid
flowchart TD
    A["Raw Text Files"] --> B["main()"]
    B --> C{"num_processes > 1?"}
    C -->|"No"| D["write_examples(job_id=0)"]
    C -->|"Yes"| E["Create Multiple Processes"]
    E --> F1["write_examples(job_id=0)"]
    E --> F2["write_examples(job_id=1)"]
    E --> F3["write_examples(job_id=N-1)"]
    F1 & F2 & F3 --> G["TFRecord Files"]
    
    subgraph "Per Process"
        H["Filter files by job_id"]
        I["Process files"]
        J["Write to assigned output files"]
    end
    
    F1 & F2 & F3 --> H --> I --> J
```

*Diagram: Parallel Processing Workflow in ELECTRA Preprocessing*

Sources: [build_pretraining_dataset.py:160-244](), [build_openwebtext_pretraining_dataset.py:30-116]()

## Command-Line Interface

Parallel processing is enabled through the `--num-processes` command-line argument when running either of the preprocessing scripts. By default, this is set to 1 (no parallelization).

Example usage:
```
python build_pretraining_dataset.py \
  --corpus-dir=/path/to/corpus \
  --vocab-file=/path/to/vocab.txt \
  --output-dir=/path/to/output \
  --num-processes=8
```

Sources: [build_pretraining_dataset.py:198-228](), [build_openwebtext_pretraining_dataset.py:76-100]()

## Implementation Details

### Job Distribution

The parallel processing logic is divided into the following components:

1. **Process Creation and Management**: The `main()` function creates and manages multiple worker processes.
2. **Work Partitioning**: Each process handles a subset of input files based on its job ID.
3. **Output Management**: Each process writes to a designated subset of output files to avoid conflicts.

```mermaid
flowchart TD
    A["main()"] --> B["Parse Arguments"]
    B --> C{"num_processes == 1?"}
    C -->|"Yes"| D["Single Process Mode"]
    C -->|"No"| E["Multiprocessing Mode"]
    
    D --> F["write_examples(0, args)"]
    
    E --> G1["Process 0"]
    E --> G2["Process 1"]
    E --> G3["..."]
    E --> G4["Process N-1"]
    
    G1 --> H1["write_examples(0, args)"]
    G2 --> H2["write_examples(1, args)"]
    G3 --> H3["..."]
    G4 --> H4["write_examples(N-1, args)"]
    
    H1 & H2 & H3 & H4 --> I["Join All Processes"]
```

*Diagram: Process Creation and Management*

Sources: [build_pretraining_dataset.py:231-240](), [build_openwebtext_pretraining_dataset.py:103-112]()

### File Partitioning

Input files are distributed evenly across processes using a simple modulo operation on the file index:

```mermaid
flowchart TD
    A["List all files in corpus_dir"] --> B["Sort files"]
    B --> C["For each (index, filename)"]
    C --> D{"index % num_processes == job_id?"}
    D -->|"Yes"| E["Process handles this file"]
    D -->|"No"| F["Skip file (handled by another process)"]
    E --> G["Shuffle assigned files"]
    G --> H["Process files sequentially"]
```

*Diagram: File Partitioning Logic*

Sources: [build_pretraining_dataset.py:180-181](), [build_openwebtext_pretraining_dataset.py:52-53]()

### Example Writing

Each process creates an `ExampleWriter` instance responsible for converting text data into TFRecord examples. To prevent file conflicts, each process is assigned a subset of the output files:

```mermaid
flowchart TD
    subgraph "ExampleWriter Initialization"
        A["ExampleWriter(job_id, ...)"] --> B["Create tokenizer"]
        B --> C["Initialize ExampleBuilder"]
        C --> D["Select output files for this job_id"]
        D --> E["Create TFRecordWriters"]
    end
    
    subgraph "File Processing"
        F["write_examples()"] --> G["For each assigned file"]
        G --> H["Read file content"]
        H --> I["Process lines through ExampleBuilder"]
        I --> J["Get TF Example"]
        J --> K["Write to appropriate TFRecord file"]
    end
```

*Diagram: Example Writer Workflow*

Sources: [build_pretraining_dataset.py:117-157](), [build_pretraining_dataset.py:139-153]()

## Output File Management

To avoid conflicts between processes, the system assigns different output files to each process. This is handled in the `ExampleWriter` initialization:

```python
for i in range(num_out_files):
  if i % num_jobs == job_id:
    output_fname = os.path.join(
        output_dir, "pretrain_data.tfrecord-{:}-of-{:}".format(
            i, num_out_files))
    self._writers.append(tf.io.TFRecordWriter(output_fname))
```

When writing examples, each process cycles through its assigned writers:

```python
self._writers[self.n_written % len(self._writers)].write(
    example.SerializeToString())
```

Sources: [build_pretraining_dataset.py:130-135](), [build_pretraining_dataset.py:146-147]()

## Special Handling for OpenWebText

The OpenWebText corpus is stored as tar files, requiring additional steps in the parallel processing workflow:

1. Each process creates a temporary directory to extract tar files
2. Files are extracted from the tar archive
3. Extracted files are processed to create examples
4. Temporary files are cleaned up

```mermaid
flowchart TD
    A["OpenWebText tar files"] --> B["Filter tar files by job_id"]
    B --> C["For each tar file"]
    C --> D["Create temporary directory"]
    D --> E["Extract tar file to temp dir"]
    E --> F["Process extracted text files"]
    F --> G["Clean up temp dir"]
    G --> C
```

*Diagram: OpenWebText Processing Workflow*

Sources: [build_openwebtext_pretraining_dataset.py:64-70]()

## Progress Monitoring

Each process provides periodic progress updates to help monitor long-running preprocessing tasks:

```mermaid
flowchart TD
    A["Process starts"] --> B["Initialize counter and timer"]
    B --> C["Process files"]
    C --> D{"Processed multiple of 10 files?"}
    D -->|"No"| C
    D -->|"Yes"| E["Log progress statistics"]
    E --> F["Calculate elapsed time"]
    F --> G["Estimate time remaining"]
    G --> H["Report examples written"]
    H --> C
```

*Diagram: Progress Monitoring Logic*

Sources: [build_pretraining_dataset.py:184-191](), [build_openwebtext_pretraining_dataset.py:57-63]()

## Performance Considerations

The parallel processing implementation provides near-linear scaling with the number of CPU cores, with some limitations:

1. **I/O Bottlenecks**: If reading from a network file system or slow storage, I/O can become a bottleneck.
2. **Memory Usage**: Each process requires memory for its example buffer and tokenizer.
3. **Optimal Process Count**: The optimal number of processes typically matches the number of available CPU cores.

For very large corpora like OpenWebText (hundreds of GB), using 8-16 processes can reduce preprocessing time from days to hours.

Sources: [build_pretraining_dataset.py:197-244](), [build_openwebtext_pretraining_dataset.py:75-116]()

---

# Page: TPU Integration

# TPU Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configure_pretraining.py](configure_pretraining.py)
- [run_pretraining.py](run_pretraining.py)

</details>



This document explains how the ELECTRA codebase integrates with Tensor Processing Units (TPUs) for efficient pre-training. It covers TPU configuration options, initialization process, and how the code is structured to support TPU-based training. For information about general pre-training, see [Pre-training Pipeline](#2).

## Overview

ELECTRA supports training on TPUs to significantly accelerate the pre-training process. The TPU integration is primarily implemented in the pre-training workflow, allowing users to leverage Google Cloud TPUs for distributed training of ELECTRA models. The codebase provides configuration options for TPU specification and handles the necessary adaptations for TPU-compatible model building.

Sources: [run_pretraining.py:401-425](), [configure_pretraining.py:86-92]()

## TPU Configuration Options

ELECTRA's `PretrainingConfig` class includes several TPU-specific configuration parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `use_tpu` | Boolean | Whether to use TPU for training (default: False) |
| `num_tpu_cores` | Integer | Number of TPU cores to use (default: 1) |
| `tpu_job_name` | String | Name for the TPU worker job |
| `tpu_name` | String | Name of the Cloud TPU to use for training |
| `tpu_zone` | String | GCE zone where the Cloud TPU is located |
| `gcp_project` | String | Project name for the Cloud TPU-enabled project |

These parameters can be specified when initializing a `PretrainingConfig` object or via command-line arguments converted to a JSON dictionary.

```python
# Example of TPU configuration via command-line
python run_pretraining.py \
  --data-dir=gs://my-bucket/data \
  --model-name=electra_base \
  --hparams='{"use_tpu": true, "tpu_name": "electra-tpu", "tpu_zone": "us-central1-a", "num_tpu_cores": 8}'
```

Sources: [configure_pretraining.py:86-92]()

## TPU Integration Architecture

The following diagram illustrates how the TPU integration is structured within the ELECTRA codebase:

```mermaid
flowchart TD
    subgraph "TPU Configuration"
        A["PretrainingConfig"] --> B["use_tpu"]
        A --> C["num_tpu_cores"]
        A --> D["tpu_name"]
        A --> E["tpu_zone"]
        A --> F["gcp_project"]
        A --> G["tpu_job_name"]
    end
    
    subgraph "TPU Setup Process"
        H["train_or_eval function"] --> I["TPUClusterResolver"]
        I --> J["TPUConfig"]
        J --> K["RunConfig"]
        K --> L["TPUEstimator"]
    end
    
    A -->|"Configures"| H
    
    subgraph "Model Adaptations"
        M["model_fn_builder"] --> N["TPUEstimatorSpec"]
        O["build_transformer"] --> P["use_one_hot_embeddings=use_tpu"]
    end
    
    H -->|"Creates"| M
    L -->|"Uses"| M
```

Sources: [run_pretraining.py:400-425](), [run_pretraining.py:351-375]()

## TPU Setup Process

Setting up TPU training involves several steps handled by the `train_or_eval` function:

1. **TPU Cluster Resolution**: If `use_tpu` is True and a `tpu_name` is provided, the code creates a `TPUClusterResolver` to locate and connect to the specified TPU
2. **TPU Configuration**: A `TPUConfig` object is created with specified iterations per loop and number of shards
3. **Run Configuration**: A `RunConfig` is created with the TPU configuration and checkpointing settings
4. **TPU Estimator Creation**: The code initializes a `TPUEstimator` with the appropriate batch sizes and model function

```mermaid
sequenceDiagram
    participant User
    participant Config as "PretrainingConfig"
    participant TPUSetup as "train_or_eval function"
    participant Estimator as "TPUEstimator"
    participant Model as "model_fn"
    
    User->>Config: Set TPU parameters
    User->>TPUSetup: Call train_or_eval
    
    TPUSetup->>TPUSetup: Check if use_tpu and tpu_name set
    
    alt use_tpu and tpu_name specified
        TPUSetup->>TPUSetup: Create TPUClusterResolver
    else No TPU specified
        TPUSetup->>TPUSetup: Skip TPU resolution
    end
    
    TPUSetup->>TPUSetup: Create TPUConfig
    TPUSetup->>TPUSetup: Create RunConfig
    TPUSetup->>Model: Build model_fn
    TPUSetup->>Estimator: Create TPUEstimator
    
    alt do_train
        TPUSetup->>Estimator: Run training
    else do_eval
        TPUSetup->>Estimator: Run evaluation
    end
```

Sources: [run_pretraining.py:392-436]()

## Model Function for TPU

The model function created by `model_fn_builder` is designed to be TPU-compatible:

1. Creates a `PretrainingModel` instance with the provided features
2. For training mode:
   - Creates an optimizer with TPU-specific adaptations
   - Returns a `TPUEstimatorSpec` with the loss, train operation, and training hooks
3. For evaluation mode:
   - Returns a `TPUEstimatorSpec` with the loss, evaluation metrics, and evaluation hooks

The `use_tpu` parameter is passed to the optimizer creation to ensure proper optimization for TPU.

Sources: [run_pretraining.py:351-389]()

## TPU-specific Model Adaptations

Several parts of the model are adapted for TPU compatibility:

1. **One-hot Embeddings**: When building the transformer model, the code sets `use_one_hot_embeddings` to `config.use_tpu` to use the more TPU-efficient embedding approach
2. **TPU Estimator Specs**: The model function creates `TPUEstimatorSpec` objects instead of regular `EstimatorSpec` objects
3. **Training Hooks**: The ETA hooks are configured differently based on whether TPUs are used

Sources: [run_pretraining.py:323-330](), [run_pretraining.py:367-375](), [run_pretraining.py:377-384]()

## Relationship Between Components

The following diagram illustrates how the different components interact during TPU-based pre-training:

```mermaid
graph TD
    subgraph "Code Components"
        Config["PretrainingConfig"]
        ModelFn["model_fn_builder"]
        TrainEval["train_or_eval"]
        PretrainData["pretrain_data.get_input_fn"]
        TPUEstimator["tf.estimator.tpu.TPUEstimator"]
        Model["PretrainingModel"]
    end

    subgraph "TPU Infrastructure"
        Resolver["TPUClusterResolver"]
        TPUConfig["TPUConfig"]
        RunConfig["RunConfig"]
    end

    Config -->|"TPU settings"| TrainEval
    TrainEval -->|"Creates"| Resolver
    Resolver -->|"Used by"| RunConfig
    TPUConfig -->|"Configures"| RunConfig
    
    TrainEval -->|"Creates"| ModelFn
    ModelFn -->|"Used by"| TPUEstimator
    RunConfig -->|"Configures"| TPUEstimator
    
    PretrainData -->|"Provides data"| TPUEstimator
    TPUEstimator -->|"Creates"| Model
    
    Config -->|"Model settings"| Model
```

Sources: [run_pretraining.py:392-436](), [run_pretraining.py:351-389]()

## Running Pre-training on TPU

To run pre-training on a TPU, follow these steps:

1. Create a Cloud TPU instance in Google Cloud Platform
2. Configure the TPU parameters in your configuration
3. Ensure your data is stored in a GCS bucket accessible by the TPU
4. Run the pre-training script with the appropriate parameters

Example command for TPU-based pre-training:

```bash
python run_pretraining.py \
  --data-dir=gs://mybucket/electra-data \
  --model-name=electra-base \
  --hparams='{
    "use_tpu": true,
    "tpu_name": "my-tpu-v3-8",
    "tpu_zone": "us-central1-a",
    "gcp_project": "my-gcp-project",
    "num_tpu_cores": 8,
    "train_batch_size": 256,
    "num_train_steps": 1000000
  }'
```

Sources: [run_pretraining.py:450-465]()

## TPU Performance Considerations

When using TPUs for ELECTRA pre-training, consider the following:

1. **Batch Size**: Larger batch sizes generally work better on TPUs. The default batch size for small models is 128, but you may want to increase this for TPU training.
2. **Sequence Length**: The `max_seq_length` parameter affects TPU memory usage. The default is 128, but larger models typically use 512.
3. **Iterations Per Loop**: The `iterations_per_loop` parameter (default: 200) determines how many steps to run on the TPU before returning to the host. Higher values improve efficiency.
4. **Data Format**: Ensure your TFRecord files are in a GCS bucket accessible to the TPU.

Sources: [configure_pretraining.py:49-54](), [configure_pretraining.py:81-84]()

## Code Structure

The following diagram shows the main classes and functions involved in TPU integration:

```mermaid
classDiagram
    class PretrainingConfig {
        +bool use_tpu
        +int num_tpu_cores
        +string tpu_name
        +string tpu_zone
        +string gcp_project
        +string tpu_job_name
        +update(kwargs)
    }
    
    class train_or_eval {
        +function(config)
    }
    
    class model_fn_builder {
        +function(config)
        +returns model_fn
    }
    
    class TPUEstimator {
        +train(input_fn, max_steps)
        +evaluate(input_fn, steps)
    }
    
    PretrainingConfig --> train_or_eval: provides configuration
    train_or_eval --> model_fn_builder: creates
    model_fn_builder --> TPUEstimator: provides model function
    train_or_eval --> TPUEstimator: creates and uses
```

Sources: [configure_pretraining.py:25-143](), [run_pretraining.py:392-436](), [run_pretraining.py:351-389]()