<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/ERNIE · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a high-level overview of the ERNIE (Enhanced language RepresentatioN with Informative Entities) codebase, which implements a knowledge-enhanced pre-trained language model toolkit. ERNIE augments BERT with structured knowledge from knowledge graphs to improve performance on knowledge-intensive natural language understanding tasks.

For detailed information about specific components, see [Core Components](#2). For step-by-step setup instructions, see [Getting Started](#1.1). For comprehensive training procedures, see [Training and Fine-tuning](#4).

## System Purpose and Capabilities

ERNIE serves as a comprehensive toolkit for integrating structured knowledge into pre-trained language models. The system processes Wikipedia text alongside knowledge graph entities to create enhanced representations that capture both linguistic and factual knowledge.

The toolkit supports two primary workflows:
- **Pre-training**: Creating knowledge-enhanced language models from Wikipedia data using masked language modeling, next sentence prediction, and entity prediction objectives
- **Fine-tuning**: Adapting pre-trained ERNIE models for downstream tasks including relation classification and entity typing

**Key Performance Improvements** over standard BERT:
| Dataset | Task | BERT F1/Acc | ERNIE F1/Acc | Improvement |
|---------|------|-------------|--------------|-------------|
| FIGER | Entity Typing | 52.04% | 57.19% | +5.15% |
| OpenEntity | Entity Typing | 73.56% | 75.56% | +2.00% |
| FewRel | Relation Classification | 84.89% | 88.32% | +3.43% |
| TACRED | Relation Classification | 66.00% | 67.97% | +1.97% |

Sources: [README.md:23-27]()

## System Architecture

The ERNIE system consists of four main subsystems that work together to process raw Wikipedia data into knowledge-enhanced language representations:

```mermaid
graph TB
    subgraph "Data_Pipeline" ["Data Processing Pipeline"]
        A[WikiExtractor.py] --> B[extract.py]
        B --> C[create_ids.py]
        C --> D[create_instances.py]
        D --> E[merge.py]
    end
    
    subgraph "Knowledge_Integration" ["Knowledge Graph Integration"]
        F[entity2id.txt]
        G[entity2vec.vec]
        H[anchor2id.txt]
    end
    
    subgraph "Core_Model" ["ERNIE Model Core"]
        I[knowledge_bert.modeling.BertModel]
        J[knowledge_bert.tokenization.BertTokenizer]
        K[knowledge_bert.optimization.BertAdam]
    end
    
    subgraph "Training_Scripts" ["Training and Evaluation"]
        L[run_pretrain.py]
        M[run_tacred.py]
        N[run_fewrel.py]
        O[run_typing.py]
        P[eval_tacred.py]
        Q[eval_fewrel.py]
        R[eval_typing.py]
        S[eval_figer.py]
    end
    
    E --> L
    F --> I
    G --> I
    H --> B
    
    I --> L
    I --> M
    I --> N
    I --> O
    
    J --> M
    J --> N
    J --> O
    
    K --> L
    K --> M
    K --> N
    K --> O
    
    M -.-> P
    N -.-> Q
    O -.-> R
    O -.-> S
```

**Data Processing Pipeline**: Transforms raw Wikipedia dumps into training-ready instances with integrated entity information using a series of preprocessing scripts.

**Knowledge Graph Integration**: Provides entity-to-ID mappings, pre-trained entity embeddings, and anchor link resolution to connect textual mentions with knowledge graph entities.

**ERNIE Model Core**: Implements the knowledge-enhanced BERT architecture with specialized tokenization, modeling, and optimization components.

**Training and Evaluation**: Supports both pre-training from scratch and fine-tuning on downstream tasks with corresponding evaluation utilities.

Sources: [README.md:41-76](), [README.md:96-148]()

## Core Knowledge Enhancement Mechanisms

ERNIE implements several key mechanisms to integrate structured knowledge with textual representations:

### Entity-Aware Input Processing

The system uses specialized tokenization that handles both regular text tokens and entity markers. Entity mentions in text are enclosed with special delimiters (`# entity #` or `$ entity $`) and mapped to knowledge graph IDs through the `anchor2id.txt` mapping file.

### Dual-Stream Architecture

```mermaid
graph LR
    subgraph "Input_Layer" ["Input Processing"]
        A[Text_Tokens] --> C[BertTokenizer]
        B[Entity_Mentions] --> D[Entity_ID_Lookup]
        D --> E[entity2vec.vec]
    end
    
    subgraph "Model_Core" ["BERT Model Core"]
        C --> F[BertEmbeddings]
        E --> F
        F --> G[BertEncoder]
        G --> H[BertPooler]
    end
    
    subgraph "Task_Heads" ["Task-Specific Outputs"]
        H --> I[BertForPreTraining]
        H --> J[BertForSequenceClassification]
        H --> K[BertForEntityTyping]
    end
    
    subgraph "Entity_Processing" ["Entity Integration"]
        G --> L[Entity_Attention]
        L --> M[Entity_Feed_Forward]
        M --> N[Combined_Representations]
    end
    
    N --> I
    N --> J
    N --> K
```

The architecture processes text and entity information through parallel pathways, combining 768-dimensional text representations with 100-dimensional entity embeddings within the transformer layers.

### Training Objectives

ERNIE extends BERT's training with three objectives:
- **Masked Language Modeling (MLM)**: Standard token prediction
- **Next Sentence Prediction (NSP)**: Sentence relationship modeling  
- **Entity Prediction**: Predicting masked entities using knowledge graph context

Sources: [README.md:3-7](), [README.md:152-157]()

## Data Processing Workflow

The system transforms raw Wikipedia data through a multi-stage pipeline:

```mermaid
graph TD
    subgraph "Wikipedia_Processing" ["Wikipedia Data Processing"]
        A[enwiki-latest-pages-articles.xml.bz2] --> B[WikiExtractor.py]
        B --> C[Clean_HTML_Documents]
    end
    
    subgraph "Entity_Extraction" ["Entity Link Processing"]
        C --> D[extract.py]
        D --> E[Anchor_Link_Extraction]
        E --> F[anchor2id.txt]
    end
    
    subgraph "Tokenization_and_Mapping" ["ID Creation and Tokenization"]
        F --> G[create_ids.py]
        G --> H[Token_and_Entity_ID_Files]
    end
    
    subgraph "Training_Instance_Creation" ["Training Data Generation"]
        H --> I[create_instances.py]
        I --> J[MLM_NSP_Entity_Instances]
        J --> K[merge.py]
        K --> L[Final_Training_Data]
    end
    
    subgraph "Knowledge_Graph_Data" ["External Knowledge"]
        M[kg_embed/entity2id.txt] --> G
        N[kg_embed/entity2vec.vec] --> I
    end
```

**Stage 1**: `WikiExtractor.py` processes compressed Wikipedia dumps to extract clean text while preserving entity anchor links.

**Stage 2**: `extract.py` processes anchor links and creates entity mention annotations, which are mapped to Wikidata IDs via `anchor2id.txt`.

**Stage 3**: `create_ids.py` tokenizes text and maps entity mentions to knowledge graph IDs using pre-trained entity embeddings.

**Stage 4**: `create_instances.py` generates training instances with MLM, NSP, and entity prediction objectives, followed by `merge.py` to create the final training dataset.

Sources: [README.md:45-60](), [README.md:62-70]()

## Supported Tasks and Evaluation

ERNIE supports fine-tuning and evaluation on four main task categories:

| Task Type | Datasets | Training Script | Evaluation Script | Key Metrics |
|-----------|----------|----------------|-------------------|-------------|
| Relation Classification | FewRel, TACRED | `run_fewrel.py`, `run_tacred.py` | `eval_fewrel.py`, `eval_tacred.py` | F1 Score |
| Entity Typing | FIGER, OpenEntity | `run_typing.py` | `eval_figer.py`, `eval_typing.py` | Accuracy, F1 Score |
| Pre-training | Wikipedia + KG | `run_pretrain.py` | N/A | Loss convergence |

### Entity Linking Integration

For datasets without existing entity annotations, the system integrates with TAGME for automatic entity linking. The `--threshold` parameter controls annotation confidence filtering, typically set to 0.3 or 0.4.

### Evaluation Utilities

The system includes specialized evaluation scripts for different metrics:
- `eval_tacred.py`, `eval_fewrel.py`: Basic accuracy calculation
- `score.py`: Comprehensive macro/micro F1 metrics computation
- `eval_figer.py`, `eval_typing.py`: Entity typing specific metrics

Sources: [README.md:96-148](), [README.md:14-27]()

## Model Deployment and Usage

ERNIE provides pre-trained models and embeddings for immediate use:

- **Pre-trained ERNIE Model**: Available via Google Drive/Tsinghua Cloud (`ernie_base.tar.gz`)
- **Knowledge Graph Embeddings**: Entity embeddings file (`kg_embed.tar.gz`) containing `entity2id.txt` and `entity2vec.vec`
- **Quick-start Example**: `code/example.py` demonstrates masked language modeling with automatic entity annotation

The system supports both full training pipelines and direct integration into existing projects through the provided model interfaces and example code.

Sources: [README.md:80-95](), [README.md:158-165]()

---

