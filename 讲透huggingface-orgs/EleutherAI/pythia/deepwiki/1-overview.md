<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/pythia · page 1 Overview · fetched 2026-11-18 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [case-studies/README.md](case-studies/README.md)
- [evals/README.md](evals/README.md)
- [utils/checksum_shards.py](utils/checksum_shards.py)
- [utils/scrape.py](utils/scrape.py)
- [utils/shard_hashes.txt](utils/shard_hashes.txt)

</details>



## Purpose and Scope

The Pythia repository is EleutherAI's project for interpreting transformers across time and scale. It provides a suite of language models designed specifically for research in interpretability, learning dynamics, and ethics/transparency. This overview introduces the key components of the Pythia ecosystem, including the model suite, data processing pipeline, training methodology, and research applications.

For detailed information about model architecture, see [Model Architecture](#1.1). For training methodology details, see [Training Methodology](#1.2). For guidance on using Pythia models, see [Model Access and Usage](#1.3).

Sources: [README.md:1-10]()

## Key Features

Pythia was developed to enable research for which existing model suites were inadequate. The project's distinguishing features include:

1. **Full Reproducibility**: All models, data, and code are publicly released, with results independently verified.
2. **Comprehensive Checkpointing**: 154 checkpoints throughout training for each model enable the study of learning dynamics.
3. **Controlled Training**: All models trained on the same data in the same order, enabling causal intervention studies.
4. **Multiple Scales**: Models range from 14M to 12B parameters, allowing scaling law studies.
5. **Data Variations**: Models trained on both standard and deduplicated datasets.
6. **Training Stability Analysis**: Multiple random seeds for certain model sizes to study training variance.

Sources: [README.md:5-10](), [README.md:47-68](), [README.md:86-98]()

## System Architecture

The Pythia repository consists of several interconnected systems working together to enable language model research. The following diagram illustrates the high-level architecture:

**Pythia System Architecture**
```mermaid
graph TD
    subgraph "Core Components"
        A["Pythia Model Suite"]
        B["Model Configurations"]
        C["Data Processing"]
        D["Evaluation Framework"]
    end
    
    subgraph "Infrastructure"
        E["GPT-NeoX Library"]
        F["Hugging Face Integration"]
    end
    
    subgraph "Research Applications"
        G["Memorization Analysis"]
        H["Bias Evaluation"]
        I["Stability Analysis\n(PolyPythias)"]
    end
    
    A --"configured by"--> B
    A --"trained on"--> C
    A --"evaluated with"--> D
    A --"powers"--> G
    A --"enables"--> H
    A --"studied by"--> I
    E --"trains"--> A
    A --"published to"--> F
    
    classDef plain fill:#fff,stroke:#333,stroke-width:1px;
    class A,B,C,D,E,F,G,H,I plain;
```

Sources: [README.md:1-16](), [README.md:28-46]()

## Model Suite

The Pythia model suite consists of several model sizes and variants, all trained using the GPT-NeoX library. The repository contains configurations for each model size, with parameters ranging from 14M to 12B.

**Pythia Model Sizes and Variants**

| Params | n_layers | d_model | n_heads | d_head | Variants |
|--------|----------|---------|---------|--------|----------|
| 14M    | 6        | 128     | 4       | 32     | Standard |
| 31M    | 6        | 256     | 8       | 32     | Standard |
| 70M    | 6        | 512     | 8       | 64     | Standard, Deduped |
| 160M   | 12       | 768     | 12      | 64     | Standard, Deduped |
| 410M   | 24       | 1024    | 16      | 64     | Standard, Deduped |
| 1B     | 16       | 2048    | 8       | 256    | Standard, Deduped |
| 1.4B   | 24       | 2048    | 16      | 128    | Standard, Deduped |
| 2.8B   | 32       | 2560    | 32      | 80     | Standard, Deduped |
| 6.9B   | 32       | 4096    | 32      | 128    | Standard, Deduped |
| 12B    | 36       | 5120    | 40      | 128    | Standard, Deduped |

For smaller models (14M to 410M), multiple versions trained with different random seeds (1-9) are available to study training stability.

**Model Suite Organization**
```mermaid
graph TD
    subgraph "Model Variants"
        A["Standard Models\n(The Pile)"]
        B["Deduped Models\n(Deduplicated Pile)"]
        C["Multiple Random Seeds\n(For 14M-410M models)"]
    end
    
    subgraph "Size Categories"
        D["Small: 14M, 31M, 70M, 160M"]
        E["Medium: 410M, 1B, 1.4B"]
        F["Large: 2.8B, 6.9B, 12B"]
    end
    
    subgraph "Checkpointing"
        G["154 Checkpoints Per Model\n(Step 0, 1, 2, 4, 8... and every 1000)"]
    end
    
    A --> D & E & F
    B --> D & E & F
    C --> D & E
    D & E & F --> G
```

Sources: [README.md:47-68](), [README.md:86-98]()

## Data Processing Pipeline

The Pythia models are trained on The Pile dataset and a deduplicated version of The Pile. The data processing pipeline involves several steps and utilities for efficient handling of large-scale data.

**Data Processing Workflow**
```mermaid
flowchart TD
    A["The Pile Dataset"] --> B["Tokenization"]
    B --> C["Sharded Files\n(.bin/.idx format)"]
    
    C --> D["checksum_shards.py\nVerify data integrity"]
    C --> E["unshard_memmap.py\nMerge shards"]
    E --> F["Memory-Mapped Dataset"]
    
    F --> G["batch_viewer.py\nInspect data"]
    F --> H["Training Pipeline"]
    
    I["shard_memmap.py\nCreate shards"] --> C
```

The repository provides utilities to:
- Verify data integrity with checksums ([utils/checksum_shards.py]())
- Merge sharded data files ([utils/unshard_memmap.py]())
- View specific portions of the training data ([utils/batch_viewer.py]())

These tools enable researchers to reproduce the exact training conditions or explore specific aspects of the training data.

Sources: [README.md:216-255](), [utils/checksum_shards.py:1-35](), [utils/shard_hashes.txt:1-84]()

## Training Methodology

All Pythia models were trained with consistent methodology to enable fair comparisons across scales:

- Each model trained for exactly 300B tokens
- Standard models trained on ~1 epoch of The Pile
- Deduped models trained on ~1.5 epochs of the deduplicated Pile (207B tokens per epoch)
- Mixed precision training (fp16 for most models, bf16 for the 1B model)
- Consistent batch size of 2M tokens
- Scale-appropriate learning rates

The training uses the GPT-NeoX library with DeepSpeed integration, and the full training process can be reproduced following the instructions in the repository.

**Training and Evaluation Flow**
```mermaid
graph TD
    A["YAML Configs\n(/models directory)"] --> B["GPT-NeoX Library"]
    C["The Pile Dataset\n(Standard or Deduped)"] --> B
    B --> D["Model Training"]
    D --> E["154 Checkpoints\n(Throughout Training)"]
    E --> F["Model Evaluation\n(LM Evaluation Harness)"]
    E --> G["Hugging Face Model Hub\nPublishing"]
    F --> H["Benchmark Results\n(/evals directory)"]
```

Sources: [README.md:47-64](), [README.md:132-214](), [evals/README.md:1-11]()

## Research Applications

The Pythia suite enables several research directions related to language model behavior, learning dynamics, and ethics:

1. **Memorization Analysis**: Study how models memorize training data across training stages
2. **Bias Evaluation**: Examine how gender bias develops and evolves during training
3. **Training Stability**: Analyze variation across models trained with different random seeds
4. **Learning Dynamics**: Investigate how knowledge develops through the training process

**Research Applications Integration**
```mermaid
flowchart LR
    subgraph "Core Assets" 
        A["Pythia Models & Checkpoints"]
    end
    
    subgraph "Analysis Dimensions"
        B1["Memorization Analysis"]
        B2["Gender Bias Evaluation"]
        B3["Training Stability\n(PolyPythias)"]
        B4["Learning Dynamics"]
    end
    
    subgraph "Implementation"
        C1["predictable-memorization/"]
        C2["analysis/bias/"]
        C3["polypythias/"]
        C4["case-studies/"]
    end
    
    A --> B1 & B2 & B3 & B4
    B1 --> C1
    B2 --> C2
    B3 --> C3
    B4 --> C4
```

Case studies and research papers using the Pythia suite are documented in the repository, with code and instructions for reproducing the results.

Sources: [README.md:12-15](), [README.md:302-342](), [case-studies/README.md:1-25]()

## Integration with External Libraries

Pythia is designed to work with several external libraries and frameworks:

1. **GPT-NeoX**: Provides the underlying infrastructure for model training and architecture
2. **Hugging Face Hub**: Hosts all model checkpoints for easy access
3. **LM Evaluation Harness**: Used for evaluating models on various benchmarks
4. **DeepSpeed**: Enables efficient distributed training

```mermaid
graph TD
    subgraph "Pythia Repository"
        A["Model Configurations"]
        B["Data Processing Tools"]
        C["Analysis Scripts"]
    end
    
    subgraph "External Systems"
        D["GPT-NeoX Library"]
        E["Hugging Face Hub"]
        F["LM Evaluation Harness"]
        G["DeepSpeed"]
    end
    
    A --> D
    D --> G
    D --> E
    D --> F
    F --> C
    B --> D
    E --> C
```

The repository provides comprehensive instructions for setting up these dependencies and reproducing the training and evaluation process.

Sources: [README.md:101-131](), [README.md:205-214]()

---

