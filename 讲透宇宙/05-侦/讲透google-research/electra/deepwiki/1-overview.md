<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/electra · page 1 Overview · fetched 2026-11-24 -->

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

