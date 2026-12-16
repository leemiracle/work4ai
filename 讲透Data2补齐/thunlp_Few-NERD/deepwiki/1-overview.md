<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/Few-NERD · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive overview of the Few-NERD system, a few-shot Named Entity Recognition framework built for research and experimentation. The system implements state-of-the-art few-shot learning algorithms for named entity recognition tasks and provides three distinct benchmark configurations for evaluation.

For detailed setup instructions, see [Getting Started](#2). For information about the data processing pipeline, see [Data Management](#3). For model implementation details, see [Models](#5).

## Purpose and Scope

Few-NERD is a large-scale, fine-grained manually annotated named entity recognition dataset and accompanying framework designed for few-shot learning research. The system contains 8 coarse-grained types, 66 fine-grained types, 188,200 sentences, 491,711 entities, and 4,601,223 tokens. The framework provides implementations of three prominent few-shot learning algorithms: Prototypical Networks, Nearest Neighbor Shot (NNShot), and Structured Shot (StructShot).

The system supports three distinct benchmark tasks:
- **SUP (Supervised)**: Traditional NER with random data splits
- **INTER**: Few-shot learning across different fine-grained types within the same coarse-grained categories
- **INTRA**: Few-shot learning across different coarse-grained types

## System Architecture

### High-Level Component Overview

```mermaid
graph TB
    subgraph "Entry Points"
        TrainDemo["train_demo.py"]
        RunSupervised["run_supervised.py"]
        DownloadScript["data/download.sh"]
    end
    
    subgraph "Core Framework"
        Framework["FewShotNERFramework"]
        WordEncoder["BERTWordEncoder"]
        Sampler["FewshotSampler"]
        DataLoader["FewShotNERDataset"]
    end
    
    subgraph "Model Implementations"
        Proto["Proto"]
        NNShot["NNShot"]
        StructShot["StructShot"]
    end
    
    subgraph "Utilities"
        Viterbi["ViterbiDecoder"]
        Metrics["EntityMetrics"]
        SupervisedUtil["SupervisedUtil"]
    end
    
    TrainDemo --> Framework
    RunSupervised --> SupervisedUtil
    DownloadScript --> DataLoader
    
    Framework --> WordEncoder
    Framework --> Sampler
    Framework --> DataLoader
    Framework --> Proto
    Framework --> NNShot
    Framework --> StructShot
    
    StructShot --> Viterbi
    Framework --> Metrics
```

Sources: [README.md:115-129](), [util/framework.py](), [util/word_encoder.py](), [util/fewshotsampler.py](), [model/proto.py](), [model/nnshot.py]()

### Training Pipeline Architecture

```mermaid
flowchart TD
    subgraph "Data Acquisition"
        CloudStorage["cloud.tsinghua.edu.cn"]
        DownloadScript["data/download.sh"]
        LocalData["Local Data Files"]
    end
    
    subgraph "Data Processing"
        FewShotNERDataset["FewShotNERDataset"]
        FewshotSampler["FewshotSampler"]
        Episodes["N-way K-shot Episodes"]
        CollateFn["collate_fn"]
    end
    
    subgraph "Training Framework"
        FewShotNERFramework["FewShotNERFramework"]
        BERTWordEncoder["BERTWordEncoder"]
        ModelSelection["Model Selection"]
    end
    
    subgraph "Model Implementations"
        ProtoModel["Proto"]
        NNShotModel["NNShot"]
        StructShotModel["StructShot"]
        ViterbiDecoder["ViterbiDecoder"]
    end
    
    CloudStorage --> DownloadScript
    DownloadScript --> LocalData
    LocalData --> FewShotNERDataset
    FewShotNERDataset --> FewshotSampler
    FewshotSampler --> Episodes
    Episodes --> CollateFn
    CollateFn --> FewShotNERFramework
    
    FewShotNERFramework --> BERTWordEncoder
    FewShotNERFramework --> ModelSelection
    ModelSelection --> ProtoModel
    ModelSelection --> NNShotModel
    ModelSelection --> StructShotModel
    StructShotModel --> ViterbiDecoder
```

Sources: [README.md:74-85](), [util/data_loader.py](), [util/framework.py](), [util/word_encoder.py](), [util/fewshotsampler.py](), [util/viterbi.py]()

## Key Components

### Framework Core

The `FewShotNERFramework` class serves as the central orchestrator for training and evaluation across all model types. It handles episode generation, batch processing, model training loops, and evaluation metrics computation. The framework supports both few-shot and supervised learning paradigms.

### Word Encoding

The `BERTWordEncoder` provides contextualized word embeddings using BERT (`bert-base-uncased`). All models in the system rely on this shared encoder for consistent feature representation across different algorithms.

### Few-Shot Episode Sampling

The `FewshotSampler` implements the N-way K-shot episode generation mechanism, supporting both K~2K shot sampling (where support and query sets can have different shot counts) and traditional K-shot sampling. Episodes can be generated dynamically during training or loaded from pre-sampled episode data.

### Model Implementations

The system provides three distinct model implementations:

| Model | Description | Key Features |
|-------|-------------|--------------|
| `Proto` | Prototypical Networks | Class prototype computation, distance-based classification |
| `NNShot` | Nearest Neighbor Shot | Instance-based classification, similarity metrics |
| `StructShot` | Structured Shot | NNShot + Viterbi decoding for sequence structure |

## Benchmark Tasks

### SUP (Supervised)

Traditional supervised NER training using random data splits across all entity types. This benchmark serves as a baseline for comparison with few-shot approaches and uses standard cross-entropy loss with full label supervision.

### INTER (Inter-Type Few-Shot)

Few-shot learning across different fine-grained types within the same coarse-grained categories. For example, training on `Person-Actor` and `Person-Director` while testing on `Person-Musician`. This task evaluates the model's ability to generalize within semantic categories.

### INTRA (Intra-Type Few-Shot)

Few-shot learning across different coarse-grained types entirely. For example, training on `Person` and `Location` types while testing on `Organization` types. This represents the most challenging few-shot scenario, requiring cross-domain generalization.

## Data Schema

Few-NERD uses a hierarchical entity type schema with 8 coarse-grained types and 66 fine-grained types. The annotation follows context-dependent labeling principles where entities are labeled according to their contextual meaning rather than their most common interpretation.

### Entity Type Hierarchy

The schema includes coarse types such as `Person`, `Location`, `Organization`, `Miscellaneous`, etc., with each containing multiple fine-grained subtypes. For example, `Person` includes subtypes like `Person-Actor`, `Person-Director`, `Person-Musician`, etc.

### Data Format

Training data follows standard NER format with `token\tlabel` pairs, using BIO tagging scheme. Labels combine coarse and fine-grained types (e.g., `B-Person-Actor`, `I-Person-Actor`).

Sources: [README.md:44-55](), [README.md:87-111](), [data/labels.txt]()

## Training Modes

The system supports multiple training configurations through the main entry point `train_demo.py`:

- **Few-shot training**: Episodic training with N-way K-shot episodes
- **Supervised training**: Traditional supervised learning via `run_supervised.py`
- **Evaluation-only**: Testing pre-trained models using `--only_test` flag

Training parameters include episode configuration (N-way, K-shot, Q-query), batch size, learning rate, and model-specific hyperparameters such as the tau parameter for StructShot's transition probability renormalization.

Sources: [README.md:153-224](), [train_demo.py](), [run_supervised.py]()

---

