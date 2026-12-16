# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This guide provides step-by-step instructions for setting up and using the ERNIE toolkit to create knowledge-enhanced pre-trained language models. ERNIE integrates structured knowledge from knowledge graphs with BERT-style language representations to improve performance on knowledge-intensive NLP tasks.

This page covers initial environment setup, data preparation, basic model usage, and simple fine-tuning examples. For detailed information about the system architecture, see [System Architecture](#1.2). For comprehensive training procedures, see [Pre-training](#4.1) and [Fine-tuning](#4.2).

## Prerequisites and System Requirements

The ERNIE toolkit requires the following dependencies:

| Component | Requirement |
|-----------|-------------|
| Python | 3.x |
| PyTorch | >= 0.4.1 |
| Additional packages | `tqdm`, `boto3`, `requests` |
| Optional (FP16) | `apex` (commit `79ad5a88e91434312b43b4a89d66226be5f2cc98`) |
| Hardware | 8 NVIDIA GPUs recommended for pre-training |

**Sources:** [README.md:32-39]()

## Core Workflow Overview

The ERNIE system follows a three-stage workflow that transforms raw Wikipedia data into knowledge-enhanced models ready for downstream tasks:

```mermaid
graph TD
    subgraph "Stage1[Data Preparation]"
        A1["enwiki-latest-pages-articles.xml.bz2"] --> B1["WikiExtractor.py"]
        B1 --> C1["extract.py"]
        C1 --> D1["create_ids.py"]
        D1 --> E1["create_insts.py"]
        E1 --> F1["merge.py"]
    end
    
    subgraph "Stage2[Pre-training]"
        F1 --> G2["run_pretrain.py"]
        H2["kg_embed/entity2vec.vec"] --> G2
        G2 --> I2["ernie_base model"]
    end
    
    subgraph "Stage3[Fine-tuning & Evaluation]" 
        I2 --> J3["run_tacred.py"]
        I2 --> K3["run_fewrel.py"]
        I2 --> L3["run_typing.py"]
        J3 --> M3["eval_tacred.py"]
        K3 --> N3["eval_fewrel.py"]
        L3 --> O3["eval_figer.py"]
        L3 --> P3["eval_typing.py"]
    end
    
    Q["data.tar.gz"] --> J3
    Q --> K3
    Q --> L3
```

**Sources:** [README.md:41-76](), [README.md:96-149]()

## Data Preparation

### Quick Setup with Pre-built Data

For immediate usage, download the pre-processed data and pre-trained models:

```bash
# Download pre-trained knowledge embeddings
wget https://cloud.tsinghua.edu.cn/f/229e8cccedc2419f987e/
tar -xvzf kg_embed.tar.gz

# Download pre-trained ERNIE model
wget https://drive.google.com/open?id=1DVGADbyEgjjpsUlmQaqN6i043SZvHPu5
tar -xvzf ernie_base.tar.gz

# Download annotated task datasets
wget https://drive.google.com/open?id=1HlWw7Q6-dFSm9jNSCh4VaBf1PlGqt9im
tar -xvzf data.tar.gz
```

### Full Data Pipeline (Optional)

To build training data from scratch, execute the complete data preparation pipeline:

```mermaid
graph LR
    subgraph "WikiProcessing[Wikipedia Processing]"
        A["wget enwiki dump"] --> B["WikiExtractor.py"]
        B --> C["extract.py"]
    end
    
    subgraph "EntityMapping[Entity Processing]"
        D["wget anchor2id.txt"] --> E["create_ids.py"]
        C --> E
        E --> F["create_insts.py"]
    end
    
    subgraph "TrainingData[Instance Creation]"
        F --> G["merge.py"]
        G --> H["pretrain_data/merge/"]
    end
```

Execute these commands sequentially:

```bash
# Step 1: Download Wikipedia dump
wget https://dumps.wikimedia.org/enwiki/latest/enwiki-latest-pages-articles.xml.bz2

# Step 2: Download entity mappings
wget -c https://cloud.tsinghua.edu.cn/f/6318808dded94818b3a1/?dl=1 -O anchor2id.txt

# Step 3: Extract and process Wikipedia content
python3 pretrain_data/WikiExtractor.py enwiki-latest-pages-articles.xml.bz2 -o pretrain_data/output -l --min_text_length 100 --filter_disambig_pages -it abbr,b,big --processes 4

# Step 4: Extract entity anchors
python3 pretrain_data/extract.py 4

# Step 5: Create token and entity IDs
python3 pretrain_data/create_ids.py 4

# Step 6: Generate training instances
python3 pretrain_data/create_insts.py 4

# Step 7: Merge training data
python3 code/merge.py
```

**Sources:** [README.md:43-60](), [README.md:62-70]()

## Basic Model Usage

### Quick Start Example

The `example.py` script demonstrates basic ERNIE usage for masked language modeling with automatic entity linking:

```bash
# Install TAGME for entity linking (if not already installed)
pip install tagme

# Run the quick-start example
python3 code/example.py
```

This example shows how to:
- Use TAGME to automatically extract entities from text
- Convert entity mentions to Wikidata IDs
- Format input for the ERNIE model
- Perform masked language model predictions

**Sources:** [README.md:158-165]()

### Fine-tuning on Downstream Tasks

ERNIE supports fine-tuning on multiple knowledge-intensive tasks. Here are examples for each supported task type:

#### Relation Classification (FewRel)

```bash
# Training
python3 code/run_fewrel.py \
    --do_train \
    --do_lower_case \
    --data_dir data/fewrel/ \
    --ernie_model ernie_base \
    --max_seq_length 256 \
    --train_batch_size 32 \
    --learning_rate 2e-5 \
    --num_train_epochs 10 \
    --output_dir output_fewrel \
    --fp16 \
    --loss_scale 128

# Evaluation
python3 code/eval_fewrel.py \
    --do_eval \
    --do_lower_case \
    --data_dir data/fewrel/ \
    --ernie_model ernie_base \
    --max_seq_length 256 \
    --output_dir output_fewrel
```

#### Entity Typing (FIGER)

```bash
# Training
python3 code/run_typing.py \
    --do_train \
    --do_lower_case \
    --data_dir data/FIGER \
    --ernie_model ernie_base \
    --max_seq_length 256 \
    --train_batch_size 2048 \
    --learning_rate 2e-5 \
    --num_train_epochs 3.0 \
    --output_dir output_figer \
    --gradient_accumulation_steps 32 \
    --threshold 0.3 \
    --fp16

# Evaluation  
python3 code/eval_figer.py \
    --do_eval \
    --data_dir data/FIGER \
    --ernie_model ernie_base \
    --output_dir output_figer
```

**Sources:** [README.md:106-136]()

## Key Configuration Parameters

Understanding these parameters is essential for effective ERNIE usage:

| Parameter | Purpose | Typical Values |
|-----------|---------|----------------|
| `--ernie_model` | Path to pre-trained ERNIE model | `ernie_base` |
| `--max_seq_length` | Maximum input sequence length | `128`, `256` |
| `--threshold` | Entity linking confidence threshold | `0.3`, `0.4` |
| `--fp16` | Enable mixed precision training | Flag (no value) |
| `--gradient_accumulation_steps` | Steps before weight update | `32` for large batches |

The `--threshold` parameter is particularly important as it controls which TAGME entity annotations are used based on their confidence scores. Lower values include more entities but may introduce noise.

**Sources:** [README.md:138-141]()

## Evaluation and Metrics

ERNIE provides evaluation scripts for each task type that output accuracy and F1 scores:

```bash
# For detailed macro/micro F1 metrics on relation classification
python3 code/score.py gold_file pred_file
```

The `gold_file` and `pred_file` can be found in the output directory specified by `--output_dir` after training completes.

Expected performance improvements over BERT:

| Dataset | Task Type | BERT F1/Acc | ERNIE F1/Acc | Improvement |
|---------|-----------|-------------|--------------|-------------|
| FIGER | Entity Typing | 52.04 | 57.19 | +5.15 |
| OpenEntity | Entity Typing | 73.56 | 75.56 | +2.00 |
| FewRel | Relation Classification | 84.89 | 88.32 | +3.43 |
| TACRED | Relation Classification | 66.00 | 67.97 | +1.97 |

**Sources:** [README.md:142-148](), [README.md:23-27]()

## Next Steps

After completing this getting started guide, you can:

- Explore detailed model architecture in [Knowledge-Enhanced BERT Model](#2.1)
- Learn about custom data preparation in [Data Preparation Pipeline](#3)
- Understand advanced training techniques in [Training and Fine-tuning](#4)
- Implement custom tasks following the patterns in [New Tasks](#6.2)

For pre-training from scratch, see [Pre-training](#4.1). Note that pre-training requires significant computational resources (8 NVIDIA-2080Ti GPUs, approximately 1 day for 1 epoch).

**Sources:** [README.md:72-78](), [README.md:150-157]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [code/example.py](code/example.py)
- [code/knowledge_bert/modeling.py](code/knowledge_bert/modeling.py)

</details>



This document describes the overall system architecture of ERNIE, explaining how the core knowledge-enhanced BERT model integrates with the data preparation pipeline, training infrastructure, and task-specific components. This architecture enables the augmentation of pre-trained language models with knowledge graph representations.

For detailed information about individual core components, see [Core Components](#2). For data preparation specifics, see [Data Preparation Pipeline](#3). For training procedures, see [Training and Fine-tuning](#4).

## Overview

ERNIE implements a knowledge-enhanced language model architecture that extends BERT with entity-aware processing capabilities. The system consists of three main subsystems: a data preparation pipeline that processes Wikipedia content and integrates knowledge graph information, a core knowledge-enhanced BERT model that processes both textual and entity representations, and task-specific training and evaluation modules.

## Core Architecture Components

The ERNIE system architecture centers around the `BertModel` class in [code/knowledge_bert/modeling.py:685-771](), which extends standard BERT with dual-stream processing for text and entities.

### Knowledge-Enhanced BERT Model

```mermaid
graph TB
    subgraph "Input Processing"
        A[input_ids] --> B["BertEmbeddings"]
        C[input_ent] --> D["Entity Embeddings"]
        E[ent_mask] --> F["Entity Masking"]
    end
    
    subgraph "BertModel Core"
        B --> G["BertEncoder"]
        D --> G
        F --> G
        G --> H["BertPooler"]
    end
    
    subgraph "Dual-Stream Layers"
        I["BertLayer (norm)"] --> J["BertAttention + BertAttention_ent"]
        K["BertLayer_simple (sim)"] --> L["BertAttention_simple"]
        M["BertLayerMix (mix)"] --> N["BertAttention_simple + Entity Integration"]
    end
    
    subgraph "Task-Specific Heads"
        H --> O["BertForPreTraining"]
        H --> P["BertForSequenceClassification"]
        H --> Q["BertForEntityTyping"]
        H --> R["BertForQuestionAnswering"]
    end
    
    G --> I
    G --> K
    G --> M
```

The `BertModel` class processes both text tokens and entity representations simultaneously. Text flows through standard BERT embeddings (`BertEmbeddings`) while entities use pre-trained knowledge graph embeddings loaded externally. The `BertEncoder` coordinates between different layer types defined in `config.layer_types`.

Sources: [code/knowledge_bert/modeling.py:685-771](), [code/knowledge_bert/modeling.py:417-449]()

### Layer Architecture Types

The system supports three types of processing layers, configured via `config.layer_types`:

| Layer Type | Class | Text Processing | Entity Processing | Integration Method |
|------------|-------|----------------|-------------------|-------------------|
| `"sim"` | `BertLayer_simple` | Standard BERT attention | Pass-through | No entity integration |
| `"norm"` | `BertLayer` | Dual attention streams | Separate entity attention | Late fusion in feed-forward |
| `"mix"` | `BertLayerMix` | Standard text attention | Entity masking only | Early fusion via masking |

```mermaid
graph LR
    subgraph "BertLayer (norm type)"
        A[hidden_states] --> B["BertAttention.self"]
        C[hidden_states_ent] --> D["BertAttention.self_ent"]
        B --> E["BertIntermediate"]
        D --> E
        E --> F["BertOutput"]
        F --> G[layer_output]
        F --> H[layer_output_ent]
    end
    
    subgraph "BertLayerMix (mix type)"
        I[hidden_states] --> J["BertAttention_simple"]
        K[hidden_states_ent] --> L["ent_mask application"]
        J --> M["BertIntermediate"]
        L --> M
        M --> N["BertOutput"]
        N --> O[layer_output]
        N --> P[layer_output_ent]
    end
```

Sources: [code/knowledge_bert/modeling.py:388-401](), [code/knowledge_bert/modeling.py:373-386](), [code/knowledge_bert/modeling.py:403-414]()

## Pre-training Architecture

The `BertForPreTraining` class implements the core pre-training model with three prediction tasks:

```mermaid
graph TB
    subgraph "Input"
        A[input_ids] --> D["BertModel"]
        B[input_ent] --> D
        C[ent_mask] --> D
    end
    
    subgraph "BertForPreTraining"
        D --> E[sequence_output]
        D --> F[pooled_output]
        E --> G["BertPreTrainingHeads"]
        F --> G
        H[candidate] --> G
    end
    
    subgraph "Prediction Heads"
        G --> I["BertLMPredictionHead<br/>(MLM Task)"]
        G --> J["seq_relationship<br/>(NSP Task)"]
        G --> K["BertEntPredictionHead<br/>(Entity Prediction)"]
    end
    
    subgraph "Loss Computation"
        I --> L["masked_lm_loss"]
        J --> M["next_sentence_loss"]
        K --> N["ent_ae_loss"]
        L --> O["total_loss = MLM + NSP + Entity"]
        M --> O
        N --> O
    end
```

The entity prediction head (`BertEntPredictionHead`) computes similarity scores between contextualized entity representations and candidate entities using matrix multiplication: `torch.matmul(hidden_states, candidate.t())`.

Sources: [code/knowledge_bert/modeling.py:774-846](), [code/knowledge_bert/modeling.py:536-547](), [code/knowledge_bert/modeling.py:500-513]()

## Data Flow and Integration Points

### Entity Processing Pipeline

```mermaid
graph LR
    subgraph "External Data"
        A["kg_embed/entity2id.txt"] --> B["Entity ID Mapping"]
        C["kg_embed/entity2vec.vec"] --> D["Entity Embeddings"]
    end
    
    subgraph "Runtime Integration"
        E["TAGME Entity Linking"] --> F["Entity Annotations"]
        B --> G["BertTokenizer.tokenize()"]
        F --> G
        G --> H["indexed_ents"]
        D --> I["torch.nn.Embedding.from_pretrained()"]
        H --> I
        I --> J["input_ent tensor"]
    end
    
    subgraph "Model Processing"
        J --> K["BertModel.forward()"]
        L["ent_mask"] --> K
        K --> M["Task-Specific Heads"]
    end
```

The entity integration follows this pattern as shown in [code/example.py:58-95]():
1. External entity linking (TAGME) identifies entities in text
2. Entity names are mapped to knowledge graph IDs via `entity2id.txt`
3. Entity IDs are converted to embeddings using `entity2vec.vec`
4. The `ent_mask` controls which positions have valid entity information

Sources: [code/example.py:22-95](), [code/knowledge_bert/modeling.py:736-771]()

## Task-Specific Model Architecture

The system provides several task-specific model classes that inherit from `PreTrainedBertModel`:

### Classification Models

```mermaid
graph TD
    subgraph "Sequence Classification"
        A["BertForSequenceClassification"] --> B["BertModel + Linear Classifier"]
        B --> C["Cross-Entropy Loss"]
    end
    
    subgraph "Entity Typing"
        D["BertForEntityTyping"] --> E["BertModel + Multi-label Classifier"]
        E --> F["BCEWithLogitsLoss"]
    end
    
    subgraph "Question Answering"
        G["BertForQuestionAnswering"] --> H["BertModel + Span Extraction"]
        H --> I["Start/End Position Prediction"]
    end
```

Each task-specific model follows the same pattern:
1. Use `BertModel` for feature extraction with entity integration
2. Apply task-specific head on pooled or sequence output
3. Compute appropriate loss function for the task

The key difference from standard BERT is that all models accept `input_ent` and `ent_mask` parameters to enable entity-aware processing.

Sources: [code/knowledge_bert/modeling.py:1023-1086](), [code/knowledge_bert/modeling.py:973-992](), [code/knowledge_bert/modeling.py:1318-1350]()

## Configuration and Layer Types

The system's architecture is controlled through the `BertConfig` class, with a critical parameter `layer_types` that defines the processing strategy:

```python
# Example configuration from modeling.py
config.layer_types = ["sim", "norm", "mix", "sim", "sim", ...]  # 12 layers total
```

The `BertEncoder` constructs layers based on this configuration:

```mermaid
graph TB
    subgraph "Layer Configuration"
        A["config.layer_types"] --> B["BertEncoder.__init__()"]
        B --> C{"Layer Type?"}
        C -->|"sim"| D["BertLayer_simple"]
        C -->|"norm"| E["BertLayer"]
        C -->|"mix"| F["BertLayerMix"]
    end
    
    subgraph "Processing Flow"
        G[hidden_states] --> H["Layer 0"]
        I[hidden_states_ent] --> H
        H --> J["Layer 1"]
        J --> K["..."]
        K --> L["Layer 11"]
        L --> M[final_hidden_states]
    end
```

This flexible architecture allows fine-tuning the balance between computational efficiency (`sim` layers) and knowledge integration capabilities (`norm` and `mix` layers).

Sources: [code/knowledge_bert/modeling.py:417-433](), [code/knowledge_bert/modeling.py:66-126]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/example.py](code/example.py)
- [code/knowledge_bert/modeling.py](code/knowledge_bert/modeling.py)

</details>



This document covers the core BERT model implementations and knowledge integration mechanisms that form the foundation of the ERNIE system. These components handle the dual-stream processing of textual tokens and knowledge graph entities, enabling knowledge-enhanced language understanding.

For information about data preparation and training instance creation, see [Data Preparation Pipeline](#3). For details about training procedures and fine-tuning, see [Training and Fine-tuning](#4).

## Architecture Overview

The ERNIE core components implement a dual-stream architecture that processes both textual representations and entity embeddings in parallel through transformer layers. The system extends the standard BERT architecture by adding entity-aware processing capabilities throughout the model stack.

### Dual-Stream Processing Architecture

```mermaid
graph TB
    subgraph "Input Layer"
        A["BertEmbeddings"] --> B["768d Token Embeddings"]
        C["Entity Embeddings"] --> D["100d Entity Embeddings"]
    end
    
    subgraph "Transformer Stack"
        B --> E["BertEncoder"]
        D --> E
        E --> F["BertLayer (x12)"]
        F --> G["BertAttention"]
        F --> H["BertIntermediate"]
        F --> I["BertOutput"]
        G --> J["BertSelfAttention (text)"]
        G --> K["BertSelfAttention (entity)"]
    end
    
    subgraph "Output Layer"
        I --> L["BertPooler"]
        I --> M["Sequence Output"]
        L --> N["Pooled Output"]
    end
    
    subgraph "Task Heads"
        N --> O["BertForSequenceClassification"]
        N --> P["BertForEntityTyping"] 
        M --> Q["BertForQuestionAnswering"]
        M --> R["BertLMPredictionHead"]
        M --> S["BertEntPredictionHead"]
    end
```

Sources: [code/knowledge_bert/modeling.py:174-202](), [code/knowledge_bert/modeling.py:417-449](), [code/knowledge_bert/modeling.py:270-289]()

## Core Model Classes

The ERNIE implementation centers around several key classes that extend standard BERT functionality with entity processing capabilities. These classes form a hierarchy that enables knowledge-enhanced language understanding.

### Model Class Hierarchy

```mermaid
graph TB
    subgraph "Base Classes"
        A["PreTrainedBertModel"] --> B["BertModel"]
        C["BertConfig"] --> B
    end
    
    subgraph "Core Components"
        B --> D["BertEmbeddings"]
        B --> E["BertEncoder"] 
        B --> F["BertPooler"]
        E --> G["BertLayer"]
        G --> H["BertAttention"]
        G --> I["BertIntermediate"]
        G --> J["BertOutput"]
    end
    
    subgraph "Task-Specific Models"
        B --> K["BertForPreTraining"]
        B --> L["BertForSequenceClassification"]
        B --> M["BertForEntityTyping"]
        B --> N["BertForQuestionAnswering"]
        B --> O["BertForMaskedLM"]
    end
    
    subgraph "Prediction Heads"
        K --> P["BertPreTrainingHeads"]
        P --> Q["BertLMPredictionHead"]
        P --> R["BertEntPredictionHead"]
        L --> S["Linear Classifier"]
        M --> T["Linear Typing Head"]
    end
```

Sources: [code/knowledge_bert/modeling.py:550-682](), [code/knowledge_bert/modeling.py:685-771](), [code/knowledge_bert/modeling.py:774-847]()

### Key Model Classes

| Class | Purpose | Key Features |
|-------|---------|--------------|
| `BertModel` | Core knowledge-enhanced BERT | Dual-stream processing, entity integration |
| `BertForPreTraining` | Pre-training with MLM, NSP, entity prediction | Three-task joint training |
| `BertForSequenceClassification` | Sequence-level classification | Entity-aware pooled representations |
| `BertForEntityTyping` | Entity type classification | Multi-label entity typing with BCELoss |
| `BertForQuestionAnswering` | Span extraction for QA | Entity-enhanced context understanding |

Sources: [code/knowledge_bert/modeling.py:685-771](), [code/knowledge_bert/modeling.py:774-847](), [code/knowledge_bert/modeling.py:1023-1086]()

## Knowledge Integration Mechanism

The core innovation of ERNIE is the integration of structured knowledge through entity embeddings that flow alongside textual representations through the transformer stack. This is implemented through a dual-attention mechanism and entity-aware feed-forward networks.

### Entity Processing Flow

```mermaid
graph LR
    subgraph "Input Processing"
        A["input_ids"] --> B["BertEmbeddings"]
        C["input_ent"] --> D["Entity Embeddings (100d)"]
        E["ent_mask"] --> F["Entity Masking"]
    end
    
    subgraph "Dual Attention"
        B --> G["BertSelfAttention (768d)"]
        D --> H["BertSelfAttention (100d, 4 heads)"]
        F --> I["Attention Mask Processing"]
    end
    
    subgraph "Feed-Forward Integration"
        G --> J["BertIntermediate"]
        H --> J
        J --> K["dense (768d -> 3072d)"]
        J --> L["dense_ent (100d -> 3072d)"]
        K --> M["Combined Activation"]
        L --> M
    end
    
    subgraph "Output Processing"
        M --> N["BertOutput"]
        N --> O["dense (3072d -> 768d)"]
        N --> P["dense_ent (3072d -> 100d)"]
        O --> Q["LayerNorm + Residual"]
        P --> R["LayerNorm_ent + Residual"]
    end
```

Sources: [code/knowledge_bert/modeling.py:270-289](), [code/knowledge_bert/modeling.py:302-324](), [code/knowledge_bert/modeling.py:338-356]()

### Entity Attention Configuration

The entity processing stream uses a separate attention configuration optimized for the lower-dimensional entity embeddings:

- **Entity Hidden Size**: 100 dimensions (vs 768 for text)
- **Entity Attention Heads**: 4 heads (vs 12 for text)  
- **Integration Point**: Feed-forward layer combines both streams
- **Masking**: `ent_mask` controls which positions have valid entities

Sources: [code/knowledge_bert/modeling.py:276-281](), [code/knowledge_bert/modeling.py:435-444]()

## Layer Type Variants

The ERNIE implementation supports different layer types that can be mixed within the same model to optimize for different processing requirements:

| Layer Type | Class | Description |
|------------|-------|-------------|
| `"sim"` | `BertLayer_simple` | Text-only processing, no entity stream |
| `"norm"` | `BertLayer` | Full dual-stream processing |
| `"mix"` | `BertLayerMix` | Simplified entity integration |

The layer configuration is specified in `BertConfig.layer_types` and allows for flexible architectures where some layers focus on text processing while others perform knowledge integration.

Sources: [code/knowledge_bert/modeling.py:403-414](), [code/knowledge_bert/modeling.py:373-386](), [code/knowledge_bert/modeling.py:423-433]()

## Pre-training Head Architecture

The pre-training model implements three prediction tasks simultaneously through specialized heads:

### Pre-training Tasks

```mermaid
graph TB
    subgraph "Input"
        A["BertModel Output"] --> B["sequence_output"]
        A --> C["pooled_output"]
        D["candidate entities"] --> E["Entity Candidates"]
    end
    
    subgraph "Prediction Heads"
        B --> F["BertLMPredictionHead"]
        C --> G["NSP Linear Layer"]
        B --> H["BertEntPredictionHead"]
        E --> H
    end
    
    subgraph "Outputs"
        F --> I["MLM Logits (vocab_size)"]
        G --> J["NSP Logits (2)"]
        H --> K["Entity Logits (candidate_size)"]
    end
    
    subgraph "Loss Functions"
        I --> L["CrossEntropyLoss (ignore_index=-1)"]
        J --> M["CrossEntropyLoss"]
        K --> N["CrossEntropyLoss"]
        L --> O["total_loss"]
        M --> O
        N --> O
    end
```

Sources: [code/knowledge_bert/modeling.py:536-547](), [code/knowledge_bert/modeling.py:500-513](), [code/knowledge_bert/modeling.py:830-844]()

The entity prediction head performs similarity computation between contextualized entity representations and candidate entity embeddings, enabling the model to predict masked entities based on their context.

Sources: [code/knowledge_bert/modeling.py:507-513](), [code/knowledge_bert/modeling.py:841-842]()

---

# Page: Knowledge-Enhanced BERT Model

# Knowledge-Enhanced BERT Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/example.py](code/example.py)
- [code/knowledge_bert/modeling.py](code/knowledge_bert/modeling.py)

</details>



This document provides detailed documentation of the core BERT model implementation with entity integration capabilities. It covers the `BertModel` class, entity processing mechanisms, and task-specific model variants including `BertForPreTraining` and downstream task models. For information about tokenization and entity processing, see [Tokenization and Entity Processing](#2.2). For training procedures, see [Pre-training](#4.1).

## Core Architecture Overview

The knowledge-enhanced BERT model extends the standard BERT architecture with dual-stream processing that handles both textual tokens and entity representations simultaneously. The core model maintains separate processing pathways for 768-dimensional text representations and 100-dimensional entity embeddings.

### Model Architecture Diagram

```mermaid
graph TB
    subgraph "Input_Processing"
        A[input_ids] --> B["BertEmbeddings"]
        C[input_ent] --> D["Entity Embeddings (100d)"]
        E[ent_mask] --> F["Entity Mask Processing"]
    end
    
    subgraph "BertModel_Core"
        B --> G["BertEncoder"]
        D --> G
        F --> G
        G --> H["BertPooler"]
    end
    
    subgraph "BertEncoder_Layers"
        I["BertLayer (norm)"] --> J["BertAttention + BertAttention_ent"]
        K["BertLayer_simple (sim)"] --> L["BertAttention_simple"]
        M["BertLayerMix (mix)"] --> N["BertAttention_simple + Entity Integration"]
        
        J --> O["BertIntermediate"]
        L --> P["BertIntermediate_simple"]  
        N --> Q["BertIntermediate with Entity Fusion"]
        
        O --> R["BertOutput (dual output)"]
        P --> S["BertOutput_simple"]
        Q --> T["BertOutput (dual output)"]
    end
    
    subgraph "Task_Heads"
        H --> U["BertForPreTraining"]
        H --> V["BertForSequenceClassification"]
        H --> W["BertForEntityTyping"]
        H --> X["BertForQuestionAnswering"]
    end
    
    G -.-> I
    G -.-> K  
    G -.-> M
```

**Sources:** [code/knowledge_bert/modeling.py:685-771](), [code/knowledge_bert/modeling.py:417-449](), [code/knowledge_bert/modeling.py:174-202]()

### Entity Integration Architecture

```mermaid
graph LR
    subgraph "Text_Stream"
        A["Text Tokens (768d)"] --> B["BertSelfAttention"]
        B --> C["BertSelfOutput"]  
        C --> D["Text Representations"]
    end
    
    subgraph "Entity_Stream"  
        E["Entity Embeddings (100d)"] --> F["BertSelfAttention_ent (4 heads)"]
        F --> G["BertSelfOutput_ent"]
        G --> H["Entity Representations"]  
    end
    
    subgraph "Fusion_Layer"
        D --> I["BertIntermediate.dense (768->3072)"]
        H --> J["BertIntermediate.dense_ent (100->3072)"] 
        I --> K["Combined Intermediate (3072d)"]
        J --> K
        K --> L["BertOutput.dense (3072->768)"]
        K --> M["BertOutput.dense_ent (3072->100)"]
    end
    
    L --> N["Updated Text (768d)"]
    M --> O["Updated Entity (100d)"]
```

**Sources:** [code/knowledge_bert/modeling.py:270-289](), [code/knowledge_bert/modeling.py:302-324](), [code/knowledge_bert/modeling.py:338-356]()

## Entity Integration Mechanism

The model implements entity integration through several key components that enable dual-stream processing:

### Attention Mechanisms

| Component | Purpose | Dimensions | Configuration |
|-----------|---------|------------|---------------|
| `BertSelfAttention` | Text attention | 768d, 12 heads | Standard BERT configuration |
| `BertSelfAttention_ent` | Entity attention | 100d, 4 heads | Entity-specific attention |
| `ent_mask` | Entity masking | Boolean mask | Controls entity visibility |

The `BertAttention` class [code/knowledge_bert/modeling.py:270-289]() processes both streams:

- Text attention uses the standard 768-dimensional hidden size with 12 attention heads
- Entity attention uses 100-dimensional representations with 4 attention heads  
- Entity masking (`ent_mask`) controls which positions contain valid entities

### Layer Types and Processing

The encoder supports three distinct layer types configured through `config.layer_types`:

```mermaid
graph TD
    A["Layer Type Configuration"] --> B["sim: BertLayer_simple"]
    A --> C["norm: BertLayer"]  
    A --> D["mix: BertLayerMix"]
    
    B --> E["Text-only processing"]
    C --> F["Dual-stream attention"]
    D --> G["Entity integration without entity attention"]
    
    E --> H["BertAttention_simple"]
    F --> I["BertAttention + BertAttention_ent"]
    G --> J["BertAttention_simple + entity fusion"]
```

**Sources:** [code/knowledge_bert/modeling.py:417-449](), [code/knowledge_bert/modeling.py:388-401](), [code/knowledge_bert/modeling.py:373-386]()

### Entity Fusion Process

The entity fusion occurs in the intermediate and output layers:

1. **Intermediate Processing** [code/knowledge_bert/modeling.py:314-324]():
   - Text representations: `dense(hidden_states)` (768 → 3072)
   - Entity representations: `dense_ent(hidden_states_ent)` (100 → 3072)  
   - Combined activation: `activation(text_projection + entity_projection)`

2. **Output Generation** [code/knowledge_bert/modeling.py:347-355]():
   - Text output: `dense(intermediate)` (3072 → 768) + residual connection
   - Entity output: `dense_ent(intermediate)` (3072 → 100) + residual connection

## Model Variants

### BertForPreTraining

The `BertForPreTraining` class [code/knowledge_bert/modeling.py:774-846]() extends standard BERT pre-training with entity prediction:

```mermaid
graph TB
    A["BertForPreTraining"] --> B["BertModel"]
    A --> C["BertPreTrainingHeads"]
    
    B --> D["sequence_output"]
    B --> E["pooled_output"]
    
    C --> F["BertLMPredictionHead"]
    C --> G["BertEntPredictionHead"] 
    C --> H["seq_relationship (NSP)"]
    
    D --> F
    D --> G
    E --> H
    
    F --> I["MLM Loss"]
    G --> J["Entity AE Loss"]
    H --> K["NSP Loss"]
    
    I --> L["total_loss"]
    J --> L
    K --> L
```

**Training Objectives:**
- **Masked Language Modeling (MLM)**: Standard token prediction
- **Next Sentence Prediction (NSP)**: Sentence relationship classification  
- **Entity Auto-Encoding**: Entity prediction using candidate entities

**Sources:** [code/knowledge_bert/modeling.py:830-846](), [code/knowledge_bert/modeling.py:536-547]()

### Task-Specific Models

| Model Class | Purpose | Output Dimensions | Key Features |
|-------------|---------|-------------------|--------------|
| `BertForSequenceClassification` | Relation classification | `num_labels` | Pooled output classification |
| `BertForEntityTyping` | Entity type prediction | `num_labels` | Binary cross-entropy loss |
| `BertForQuestionAnswering` | Span extraction | 2 (start/end) | Token-level classification |
| `BertForMultipleChoice` | Multiple choice QA | `num_choices` | Choice-wise scoring |

**Sources:** [code/knowledge_bert/modeling.py:1023-1086](), [code/knowledge_bert/modeling.py:973-992](), [code/knowledge_bert/modeling.py:1263-1350]()

### Model Configuration

The `BertConfig` class [code/knowledge_bert/modeling.py:66-153]() supports entity-specific parameters:

```python
# Key configuration parameters
vocab_size: int                    # Text vocabulary size  
hidden_size: int = 768            # Text hidden dimension
num_hidden_layers: int = 12       # Number of transformer layers
num_attention_heads: int = 12     # Text attention heads
layer_types: List[str] = None     # Layer type configuration ["sim", "norm", "mix"]
```

## Usage Example

The following demonstrates basic model usage with entity integration:

```mermaid
graph LR
    A["Raw Text + Entities"] --> B["BertTokenizer.tokenize"]
    B --> C["indexed_tokens"]
    B --> D["indexed_ents"] 
    
    C --> E["tokens_tensor"]
    D --> F["ents_tensor"]
    
    G["entity2vec.vec"] --> H["embed = nn.Embedding.from_pretrained"]
    H --> I["ents_tensor = embed(ents_tensor + 1)"]
    
    E --> J["BertModel.forward"]
    I --> J
    K["ent_mask"] --> J
    
    J --> L["sequence_output, pooled_output"]
```

**Key Steps:**
1. Tokenize text with entity annotations using `BertTokenizer`
2. Convert entities to embeddings using pre-trained `entity2vec.vec`
3. Apply entity mask to control entity visibility
4. Forward pass through `BertModel` with both text and entity inputs

**Sources:** [code/example.py:42-108](), [code/knowledge_bert/modeling.py:736-771]()

## Model Loading and Initialization

Models can be loaded using the `from_pretrained` class method [code/knowledge_bert/modeling.py:578-682]():

- Supports loading from pretrained model archives or local directories
- Handles parameter mapping between different model versions
- Initializes entity-specific components with appropriate dimensions
- Returns both the loaded model and any missing parameter keys

**Sources:** [code/knowledge_bert/modeling.py:578-682](), [code/example.py:85-86]()

---

# Page: Tokenization and Entity Processing

# Tokenization and Entity Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/knowledge_bert/tokenization.py](code/knowledge_bert/tokenization.py)
- [pretrain_data/tokenization.py](pretrain_data/tokenization.py)

</details>



This document covers the tokenization pipeline in ERNIE, which extends standard BERT tokenization to handle entity-aware processing. The system maintains alignment between text tokens and knowledge graph entities throughout the tokenization process, enabling the integration of structured knowledge with linguistic representations.

For information about the core BERT model architecture that uses these tokenized inputs, see [Knowledge-Enhanced BERT Model](#2.1). For details about training instance creation that relies on this tokenization, see [Training Instance Creation](#3.3).

## Overview

ERNIE's tokenization system extends BERT's WordPiece tokenization with entity awareness. The key innovation is maintaining entity-token alignment throughout the multi-stage tokenization process, ensuring that entity embeddings can be correctly applied to their corresponding text spans during model training and inference.

```mermaid
graph TD
    A["Raw Text + Entity Annotations"] --> B["BasicTokenizer.tokenize()"]
    B --> C["Punctuation Splitting + Lowercasing"]
    C --> D["WordpieceTokenizer.tokenize()"]
    D --> E["Subword Tokenization"]
    E --> F["Token IDs + Entity IDs"]
    
    G["Entity Mentions"] --> H["whitespace_tokenize_ent()"]
    H --> I["Entity Position Tracking"]
    I --> B
    
    F --> J["BertModel Input"]
    
    style A fill:#e1f5fe
    style F fill:#e8f5e8
    style J fill:#fff3e0
```

*Entity-Aware Tokenization Pipeline*

Sources: [code/knowledge_bert/tokenization.py:74-116](), [code/knowledge_bert/tokenization.py:133-145]()

## Standard Tokenization Components

The system builds upon standard BERT tokenization components, with implementations in both the pre-training pipeline and the core knowledge BERT module.

### Core Tokenizer Classes

| Class | Location | Purpose |
|-------|----------|---------|
| `FullTokenizer` | [pretrain_data/tokenization.py:162-184]() | Complete tokenization pipeline for pre-training |
| `BertTokenizer` | [code/knowledge_bert/tokenization.py:118-203]() | Entity-aware tokenizer for model training |
| `BasicTokenizer` | Both modules | Handles punctuation, casing, and basic text processing |
| `WordpieceTokenizer` | Both modules | Subword tokenization using WordPiece algorithm |

### Vocabulary Management

The vocabulary loading and token conversion functions are shared between implementations:

```mermaid
graph LR
    A["vocab.txt"] --> B["load_vocab()"]
    B --> C["vocab dictionary"]
    C --> D["convert_tokens_to_ids()"]
    C --> E["convert_ids_to_tokens()"]
    
    F["Token Sequence"] --> D
    D --> G["ID Sequence"]
    G --> E
    E --> H["Token Sequence"]
```

*Vocabulary Processing Flow*

Sources: [pretrain_data/tokenization.py:121-151](), [code/knowledge_bert/tokenization.py:51-63]()

## Entity-Aware Tokenization Extensions

The key innovation in ERNIE's tokenization is the entity-aware processing that maintains alignment between tokens and their corresponding entities.

### Entity-Token Alignment Function

The `whitespace_tokenize_ent` function performs entity-aware whitespace tokenization:

```mermaid
graph TD
    A["Text: 'Barack Obama was born'"] --> B["Entity Annotations: [(obama_entity, 6, 12)]"]
    B --> C["whitespace_tokenize_ent()"]
    C --> D["Token-Entity Pairs"]
    D --> E["[('Barack', 'UNK'), ('Obama', 'obama_entity'), ('was', 'UNK'), ('born', 'UNK')]"]
    
    F["Position Mapping"] --> C
    G["Entity Dictionary: {6: obama_entity}"] --> C
```

*Entity-Token Alignment Process*

The function creates a position-based mapping where entities are associated with tokens based on their starting positions in the text.

Sources: [code/knowledge_bert/tokenization.py:74-116]()

### Modified Basic Tokenization

The `BasicTokenizer.tokenize` method is extended to handle entity information:

```mermaid
graph TD
    A["Text + Entities"] --> B["_clean_text()"]
    B --> C["Update Entity Positions"]
    C --> D["whitespace_tokenize_ent()"]
    D --> E["For Each Token-Entity Pair"]
    E --> F["Apply Lowercasing"]
    F --> G["Strip Accents"]
    G --> H["_run_split_on_punc()"]
    H --> I["Propagate Entity Labels"]
    I --> J["Output Token-Entity Pairs"]
    
    style C fill:#ffeb3b
    style I fill:#ffeb3b
```

*Entity-Aware Basic Tokenization*

Key features:
- **Position Updates**: Entity positions are adjusted when characters are removed during text cleaning [code/knowledge_bert/tokenization.py:221-226]()
- **Entity Propagation**: When tokens are split by punctuation, only the first subtoken retains the entity label, others get "UNK" [code/knowledge_bert/tokenization.py:242]()

Sources: [code/knowledge_bert/tokenization.py:217-247]()

### WordPiece Integration

The entity information flows through WordPiece tokenization:

```mermaid
graph TD
    A["Token-Entity Pairs"] --> B["WordpieceTokenizer.tokenize()"]
    B --> C["Subword Splitting"]
    C --> D["First Subtoken Keeps Entity"]
    D --> E["Remaining Subtokens: 'UNK'"]
    E --> F["Final Token-Entity Alignment"]
    
    G["'Obama' -> ['O', '##bama']"] --> H["[('O', 'obama_entity'), ('##bama', 'UNK')]"]
```

*Entity Preservation in WordPiece Tokenization*

Sources: [code/knowledge_bert/tokenization.py:137-144]()

## Token-Entity Processing Pipeline

The complete pipeline maintains entity information through all tokenization stages:

### Input Processing

| Component | Input | Output | Entity Handling |
|-----------|-------|--------|-----------------|
| Text Cleaning | Raw text + entities | Clean text + updated positions | Position adjustment for removed chars |
| Basic Tokenization | Clean text + entities | Word tokens + entity labels | Entity assignment to word boundaries |
| WordPiece Tokenization | Word tokens + entities | Subword tokens + entity labels | Entity preservation on first subtoken |

### Entity Label Propagation Rules

1. **Word-level entities**: Assigned to tokens that start at entity positions
2. **Punctuation splitting**: Entity label goes to first resulting token
3. **WordPiece splitting**: Entity label goes to first subword, others get "UNK"
4. **Unknown positions**: Tokens not matching entity positions get "UNK"

Sources: [code/knowledge_bert/tokenization.py:94-114](), [code/knowledge_bert/tokenization.py:242]()

## Integration with ERNIE Architecture

The tokenized output integrates with the broader ERNIE system:

```mermaid
graph TD
    A["BertTokenizer.tokenize()"] --> B["Token IDs"]
    A --> C["Entity Labels"]
    
    B --> D["BertEmbeddings"]
    C --> E["Entity ID Lookup"]
    E --> F["Entity Embeddings"]
    
    D --> G["Text Representations"]
    F --> H["Entity Representations"]
    
    G --> I["BertEncoder"]
    H --> I
    
    J["entity2id.txt"] --> E
    K["entity2vec.vec"] --> F
```

*Tokenization Integration with ERNIE Model*

### Output Format

The tokenizer produces parallel sequences:
- **Token IDs**: Standard BERT vocabulary indices
- **Entity Labels**: Either entity identifiers or "UNK" for non-entity tokens

This dual-stream output enables the model to apply both word embeddings and entity embeddings to the appropriate tokens during forward passes.

Sources: [code/knowledge_bert/tokenization.py:147-158]()

## Usage Patterns

### Pre-training Pipeline

The pre-training system uses the standard `FullTokenizer` for initial data processing, while entity information is handled separately during training instance creation.

### Fine-tuning Tasks

Task-specific scripts use the entity-aware `BertTokenizer` to maintain entity-token alignment during fine-tuning on downstream tasks like relation classification and entity typing.

Sources: [pretrain_data/tokenization.py:162-184](), [code/knowledge_bert/tokenization.py:118-145]()

---

# Page: Optimization and Training

# Optimization and Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/knowledge_bert/__init__.py](code/knowledge_bert/__init__.py)
- [code/knowledge_bert/optimization.py](code/knowledge_bert/optimization.py)

</details>



This document covers the optimization and training infrastructure for knowledge-enhanced BERT models in the ERNIE system. It focuses on the specialized optimizer implementations and learning rate scheduling mechanisms that support both pre-training and fine-tuning of knowledge-enhanced language models.

For information about the actual training procedures and scripts, see [Pre-training](#4.1) and [Fine-tuning](#4.2). For details about the underlying model architecture being optimized, see [Knowledge-Enhanced BERT Model](#2.1).

## Overview

The optimization system in ERNIE centers around the `BertAdam` optimizer, which implements a specialized version of the Adam optimization algorithm with weight decay corrections and learning rate scheduling specifically designed for BERT-style models. This optimizer supports the unique requirements of training knowledge-enhanced models that integrate both textual and entity representations.

## BertAdam Optimizer Architecture

The `BertAdam` class provides the core optimization functionality with several key enhancements over standard Adam:

```mermaid
graph TB
    subgraph "BertAdam Optimizer"
        A[params] --> B["BertAdam.__init__()"]
        C[lr] --> B
        D[warmup] --> B
        E[t_total] --> B
        F[schedule] --> B
        
        B --> G["State Initialization"]
        G --> H["next_m: gradient momentum"]
        G --> I["next_v: gradient variance"]
        G --> J["step: current step"]
        
        K["step()"] --> L["Gradient Clipping"]
        L --> M["Momentum Updates"]
        M --> N["Weight Decay Application"]
        N --> O["Learning Rate Scheduling"]
        O --> P["Parameter Updates"]
        
        Q["get_lr()"] --> R["SCHEDULES lookup"]
        R --> S["lr_scheduled calculation"]
    end
    
    subgraph "Scheduling Functions"
        T["warmup_cosine()"] --> U["SCHEDULES dict"]
        V["warmup_constant()"] --> U
        W["warmup_linear()"] --> U
        U --> R
    end
```

**Sources:** [code/knowledge_bert/optimization.py:45-163]()

## Learning Rate Scheduling Mechanisms

The optimization system supports three distinct learning rate scheduling strategies implemented as standalone functions:

| Schedule Type | Function | Behavior |
|---------------|----------|----------|
| Linear Warmup | `warmup_linear` | Linear increase during warmup, then linear decay |
| Constant Warmup | `warmup_constant` | Linear increase during warmup, then constant |
| Cosine Warmup | `warmup_cosine` | Linear increase during warmup, then cosine decay |

### Scheduling Implementation Details

```mermaid
graph LR
    subgraph "Learning Rate Calculation"
        A["current_step"] --> B["step/t_total ratio"]
        B --> C{"step < warmup?"}
        C -->|Yes| D["warmup_phase()"]
        C -->|No| E["decay_phase()"]
        
        D --> F["lr * (step/warmup)"]
        E --> G["lr * schedule_function()"]
        
        F --> H["lr_scheduled"]
        G --> H
        H --> I["Parameter Update"]
    end
    
    subgraph "Schedule Functions"
        J["warmup_linear"] --> K["1.0 - x"]
        L["warmup_constant"] --> M["1.0"]
        N["warmup_cosine"] --> O["0.5 * (1.0 + cos(π*x))"]
    end
```

**Sources:** [code/knowledge_bert/optimization.py:23-42]()

## Optimizer Configuration Parameters

The `BertAdam` optimizer accepts the following configuration parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `lr` | required | Base learning rate |
| `warmup` | -1 | Warmup proportion of total steps (-1 disables) |
| `t_total` | -1 | Total training steps (-1 for constant LR) |
| `schedule` | 'warmup_linear' | Scheduling strategy |
| `b1` | 0.9 | Adam beta1 parameter |
| `b2` | 0.999 | Adam beta2 parameter |
| `e` | 1e-6 | Adam epsilon parameter |
| `weight_decay` | 0.01 | L2 weight decay coefficient |
| `max_grad_norm` | 1.0 | Gradient clipping threshold |

**Sources:** [code/knowledge_bert/optimization.py:59-61]()

## Weight Decay Implementation

The optimizer implements proper weight decay handling that avoids interaction with momentum parameters:

```mermaid
graph TD
    subgraph "Weight Decay Process"
        A["Gradient Computation"] --> B["Momentum Updates"]
        B --> C["next_m = β₁*m + (1-β₁)*grad"]
        B --> D["next_v = β₂*v + (1-β₂)*grad²"]
        
        C --> E["Adam Update Calculation"]
        D --> E
        E --> F["update = next_m / (√next_v + ε)"]
        
        F --> G{"weight_decay > 0?"}
        G -->|Yes| H["update += weight_decay * params"]
        G -->|No| I["Apply Learning Rate"]
        H --> I
        
        I --> J["params -= lr_scheduled * update"]
    end
```

**Sources:** [code/knowledge_bert/optimization.py:143-153]()

## Integration with Training Pipeline

The `BertAdam` optimizer integrates with the broader ERNIE training ecosystem through a standardized interface:

```mermaid
graph TB
    subgraph "Training Scripts"
        A["run_pretrain.py"] --> B["BertAdam initialization"]
        C["run_tacred.py"] --> B
        D["run_fewrel.py"] --> B
        E["run_typing.py"] --> B
    end
    
    subgraph "Optimizer Integration"
        B --> F["Model Parameters"]
        F --> G["Parameter Groups"]
        G --> H["Gradient Computation"]
        H --> I["BertAdam.step()"]
        
        I --> J["Gradient Clipping"]
        J --> K["Momentum Updates"]
        K --> L["Weight Decay"]
        L --> M["LR Scheduling"]
        M --> N["Parameter Updates"]
    end
    
    subgraph "Knowledge-Enhanced Features"
        O["Text Parameters"] --> G
        P["Entity Parameters"] --> G
        Q["Attention Parameters"] --> G
    end
```

**Sources:** [code/knowledge_bert/__init__.py:7](), [code/knowledge_bert/optimization.py:1-163]()

## Gradient Clipping and Stability

The optimization system includes gradient clipping mechanisms to ensure training stability:

```mermaid
graph LR
    subgraph "Gradient Processing"
        A["Raw Gradients"] --> B{"max_grad_norm > 0?"}
        B -->|Yes| C["clip_grad_norm_()"]
        B -->|No| D["Skip Clipping"]
        
        C --> E["Clipped Gradients"]
        D --> E
        E --> F["Momentum Updates"]
        
        F --> G["Bias Correction"]
        G --> H["Parameter Updates"]
    end
```

**Sources:** [code/knowledge_bert/optimization.py:126-128]()

## Module Exports and Dependencies

The optimization module is exported through the main package interface and depends on core PyTorch optimization components:

```mermaid
graph TB
    subgraph "Dependencies"
        A["torch.optim.Optimizer"] --> B["BertAdam"]
        C["torch.optim.optimizer.required"] --> B
        D["torch.nn.utils.clip_grad_norm_"] --> B
        E["math"] --> F["Scheduling Functions"]
    end
    
    subgraph "Package Structure"
        B --> G["knowledge_bert.optimization"]
        G --> H["knowledge_bert.__init__"]
        H --> I["Public API"]
    end
    
    subgraph "Usage in Training"
        I --> J["Pre-training Scripts"]
        I --> K["Fine-tuning Scripts"]
        I --> L["Evaluation Scripts"]
    end
```

**Sources:** [code/knowledge_bert/__init__.py:7](), [code/knowledge_bert/optimization.py:17-21]()

---

# Page: Data Preparation Pipeline

# Data Preparation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/create_instances.py](code/create_instances.py)
- [pretrain_data/extract.py](pretrain_data/extract.py)
- [pretrain_data/wiki_entity](pretrain_data/wiki_entity)
- [pretrain_data/wiki_token](pretrain_data/wiki_token)

</details>



The data preparation pipeline transforms raw Wikipedia dumps into training-ready instances for ERNIE pre-training. This system processes Wikipedia content to extract both textual information and entity knowledge, creating training data that integrates natural language understanding with structured knowledge from knowledge graphs.

For information about the core ERNIE model architecture that consumes this prepared data, see [Knowledge-Enhanced BERT Model](#2.1). For details about the actual pre-training process, see [Pre-training](#4.1).

## Overview

The data preparation pipeline consists of several sequential stages that transform Wikipedia content into binary training instances suitable for knowledge-enhanced pre-training:

**Wikipedia Processing Flow**
```mermaid
graph TD
    A["enwiki-latest-pages-articles.xml.bz2"] --> B["WikiExtractor.py"]
    B --> C["Clean HTML Documents"]
    C --> D["extract.py"]
    D --> E["pretrain_data/ann/ Annotated Files"]
    
    F["utils.py get_anchors"] --> G["all_anchors_name.json"]
    G --> H["create_anchor.py"]
    H --> I["anchor2id.txt"]
    
    E --> J["create_ids.py"]
    I --> J
    J --> K["pretrain_data/raw/ Token/Entity Files"]
    
    K --> L["create_instances.py"]
    M["kg_embed/entity2id.txt"] --> L
    L --> N["pretrain_data/data/ Binary Instances"]
    
    N --> O["merge.py"]
    O --> P["pretrain_data/merge/ Final Training Data"]
```

Sources: High-level system diagrams, [pretrain_data/extract.py](), [code/create_instances.py]()

## Wikipedia Content Extraction

The pipeline begins by processing Wikipedia dumps to extract clean textual content while preserving entity link information.

### WikiExtractor Processing

The `WikiExtractor.py` tool converts compressed Wikipedia XML dumps into clean HTML documents, removing MediaWiki markup while preserving article structure and hyperlinks.

### Entity Link Extraction

The `extract.py` script processes WikiExtractor output to extract entity information:

**Entity Extraction Process**
```mermaid
graph LR
    A["pretrain_data/output/ HTML Files"] --> B["extract.py"]
    B --> C["BeautifulSoup Parser"]
    C --> D["Extract Anchor Links"]
    D --> E["Format Entity Mappings"]
    E --> F["pretrain_data/ann/ Annotated Files"]
    
    G["HTML <a> tags"] --> H["anchor text + href"]
    H --> I["[_map_] separated pairs"]
    I --> J["[_end_] separated entries"]
```

The extraction process:
1. Parses HTML documents using BeautifulSoup
2. Extracts all `<a>` tags to identify entity mentions
3. Maps anchor text to Wikipedia URLs
4. Formats output with special separators for downstream processing

Sources: [pretrain_data/extract.py:27-43]()

## Entity ID Mapping

Entity mentions must be mapped to consistent knowledge graph identifiers for model training.

### Anchor to Entity Mapping

The system creates mappings between Wikipedia anchor text and Wikidata entity IDs:

| Component | Purpose | Output Format |
|-----------|---------|---------------|
| `get_anchors` function | Extract unique anchor texts | JSON list of anchor strings |
| `create_anchor.py` | Query MediaWiki API for entity IDs | `anchor_text \t entity_id` |
| `anchor2id.txt` | Final anchor-to-ID mappings | Tab-separated mapping file |

### Entity Embedding Integration

The pipeline integrates pre-computed entity embeddings from the knowledge graph:

- `kg_embed/entity2id.txt`: Maps entity names to integer IDs
- `kg_embed/entity2vec.vec`: 100-dimensional entity embeddings

Sources: [code/create_instances.py:50-59]()

## Training Instance Creation

The `create_instances.py` script generates training instances that combine masked language modeling with entity prediction tasks.

### Input Processing

**Training Instance Creation Flow**
```mermaid
graph TD
    A["input_file_token"] --> B["Token Sequences"]
    C["input_file_entity"] --> D["Entity ID Sequences"]
    E["kg_embed/entity2id.txt"] --> F["Entity Mapping Dict"]
    
    B --> G["create_training_instances"]
    D --> G
    F --> G
    
    G --> H["create_instances_from_document"]
    H --> I["Sequence Pair Creation"]
    I --> J["Masked LM Predictions"]
    J --> K["Binary Dataset Output"]
```

### Instance Generation Strategy

The system creates training instances using several key techniques:

**Sequence Pair Construction**: Each training instance consists of two text segments (A and B) following BERT's approach, with 50% probability of using random next sentence for Next Sentence Prediction (NSP) task.

**Entity Processing**: Entity sequences are aligned with token sequences, with special handling:
- Unknown entities marked as `-1`
- Consecutive identical entities deduplicated (e.g., `Q123 Q123 Q123` becomes `d[Q123] -1 -1`)
- Entity masks generated to identify valid entity positions

**Masked Language Modeling**: Tokens are masked with 15% probability using the standard BERT masking strategy:
- 80% replaced with `[MASK]` token (ID 103)
- 10% kept unchanged
- 10% replaced with random vocabulary token

Sources: [code/create_instances.py:44-99](), [code/create_instances.py:211-248]()

### Output Format

Training instances are serialized as concatenated integer tensors:

```
[input_ids] + [input_mask] + [segment_ids] + [masked_lm_labels] + [entity] + [entity_mask] + [next_sentence_label]
```

Each instance contains:
- `input_ids`: Tokenized input with `[CLS]`, `[SEP]` tokens
- `input_mask`: Attention mask for valid positions
- `segment_ids`: Segment labels (0 for segment A, 1 for segment B)
- `masked_lm_labels`: Labels for masked positions (-1 for unmasked)
- `entity`: Entity ID sequence aligned with tokens
- `entity_mask`: Binary mask for valid entity positions
- `next_sentence_label`: Binary NSP label

**Training Instance Structure**
```mermaid
graph LR
    A["[CLS]"] --> B["Segment A Tokens"]
    B --> C["[SEP]"]
    C --> D["Segment B Tokens"]
    D --> E["[SEP]"]
    
    F["Entity -1"] --> G["Segment A Entities"]
    G --> H["Entity -1"]
    H --> I["Segment B Entities"]
    I --> J["Entity -1"]
    
    style A fill:#f9f9f9
    style C fill:#f9f9f9
    style E fill:#f9f9f9
    style F fill:#e8f5e8
    style H fill:#e8f5e8
    style J fill:#e8f5e8
```

Sources: [code/create_instances.py:175-204]()

## Data Quality Control

The pipeline implements several quality control mechanisms:

### Entity Density Filtering

Training instances must contain at least 5 valid entities to ensure sufficient knowledge integration:

```python
if len([x for x in entity if x > -1]) >= 5:
    ds.add_item(torch.IntTensor(...))
```

### Sequence Length Management

The system handles variable sequence lengths through:
- Target sequence length sampling (with `short_seq_prob` for shorter sequences)
- Truncation of overly long sequence pairs
- Padding to `max_seq_length` for batch processing

### Entity Alignment Validation

Entity sequences are validated to ensure proper alignment with token sequences, with assertion checks throughout the processing pipeline.

Sources: [code/create_instances.py:203-204](), [code/create_instances.py:252-266]()

## Output Dataset Format

The final output uses the `indexed_dataset` format for efficient loading during training:

| File Extension | Content |
|----------------|---------|
| `.bin` | Binary tensor data |
| `.idx` | Index mapping for efficient random access |

This format enables memory-mapped dataset loading during training, supporting efficient batch sampling for large-scale pre-training.

Sources: [code/create_instances.py:48](), [code/create_instances.py:276](), [code/create_instances.py:100]()

---

# Page: Wikipedia Processing

# Wikipedia Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pretrain_data/WikiExtractor.py](pretrain_data/WikiExtractor.py)
- [pretrain_data/extract.py](pretrain_data/extract.py)

</details>



This document covers the Wikipedia processing pipeline that extracts and cleans Wikipedia content for ERNIE pre-training. The system transforms raw Wikipedia XML dumps into structured training data with preserved entity linking information.

For information about entity processing and knowledge graph integration, see [Entity Processing and Mapping](#3.2). For training instance creation from processed Wikipedia data, see [Training Instance Creation](#3.3).

## Overview

The Wikipedia processing pipeline consists of two main stages: initial text extraction and anchor link processing. The system processes Wikipedia XML dumps to extract clean text while preserving critical entity linking information needed for knowledge-enhanced pre-training.

```mermaid
graph TD
    A["enwiki-latest-pages-articles.xml.bz2"] --> B["WikiExtractor.py"]
    B --> C["pretrain_data/output/<br/>HTML documents"]
    C --> D["extract.py"]
    D --> E["pretrain_data/ann/<br/>Processed documents with anchors"]
    
    F["Configuration Options"] --> B
    G["Multiprocessing Pool"] --> D
```
**Wikipedia Processing Pipeline**

Sources: [pretrain_data/WikiExtractor.py:1-3296](), [pretrain_data/extract.py:1-56]()

## WikiExtractor Processing

The `WikiExtractor.py` tool serves as the foundation of Wikipedia processing, converting raw XML dumps into clean, structured HTML documents. This is a customized version of the standard WikiExtractor with specific configurations for ERNIE's requirements.

### Core Extraction Process

The `Extractor` class handles individual Wikipedia articles through several processing stages:

```mermaid
graph TD
    A["Raw Wikipedia XML"] --> B["pages_from()"]
    B --> C["Extractor.extract()"]
    C --> D["transform()"]
    D --> E["wiki2text()"]
    E --> F["clean()"]
    F --> G["<doc> formatted output"]
    
    H["Template expansion"] --> D
    I["Link processing"] --> E
    J["HTML cleaning"] --> F
```
**WikiExtractor Article Processing Flow**

The extraction process preserves essential structural elements while removing Wikipedia markup:

| Processing Stage | Function | Purpose |
|------------------|----------|---------|
| Template Expansion | `expand()` | Resolves Wikipedia templates and parser functions |
| Wiki Markup Conversion | `wiki2text()` | Converts wiki syntax to clean text |
| HTML Cleaning | `clean()` | Removes unwanted HTML elements and comments |
| Link Processing | `replaceInternalLinks()` | Handles internal Wikipedia links |

Sources: [pretrain_data/WikiExtractor.py:538-664](), [pretrain_data/WikiExtractor.py:693-812]()

### Configuration and Options

The `options` namespace controls extraction behavior through key parameters:

```python
# Key configuration options used in ERNIE processing
options.keepLinks = True      # Preserve anchor links for entity processing
options.expand_templates = True   # Expand Wikipedia templates
options.keepSections = True   # Maintain section structure
options.min_text_length = 0  # Accept all article lengths
```

The system uses multiprocessing through `extract_process()` and `reduce_process()` functions to handle large Wikipedia dumps efficiently.

Sources: [pretrain_data/WikiExtractor.py:109-205](), [pretrain_data/WikiExtractor.py:3009-3103]()

## Anchor Link Extraction

The `extract.py` script processes WikiExtractor output to extract and preserve anchor link information crucial for entity linking in ERNIE.

### Anchor Processing Workflow

```mermaid
graph TD
    A["pretrain_data/output/*"] --> B["BeautifulSoup parsing"]
    B --> C["Extract doc elements"]
    C --> D["Process anchor tags"]
    D --> E["Create anchor mappings"]
    E --> F["pretrain_data/ann/*"]
    
    G["Multiprocessing Pool"] --> B
    H["Link text extraction"] --> D
    I["URL href extraction"] --> D
```
**Anchor Link Processing Pipeline**

The `run_proc()` function processes files in parallel, extracting anchor information from each document:

1. **Document Parsing**: Uses BeautifulSoup to parse HTML output from WikiExtractor
2. **Anchor Extraction**: Identifies `<a>` tags and extracts both link text and target URLs
3. **Format Conversion**: Creates structured mappings between anchor text and destinations
4. **Output Generation**: Saves processed documents with embedded anchor information

### Anchor Data Format

The system creates a specific format for preserving anchor information:

```
[document_content][_end_][anchor_text][_map_][href_url][_end_][next_anchor][_map_][next_href][_end_]...
```

This format allows downstream processing to reconstruct the relationship between text mentions and their corresponding Wikipedia entities.

Sources: [pretrain_data/extract.py:17-48]()

## Processing Configuration

### File Organization

The Wikipedia processing system uses a structured directory layout:

| Directory | Purpose | Content |
|-----------|---------|---------|
| `pretrain_data/output/` | WikiExtractor output | Raw extracted HTML documents |
| `pretrain_data/ann/` | Processed documents | Documents with anchor link information |

### Multiprocessing Implementation

Both processing stages use Python's `multiprocessing.Pool` for parallel execution:

```mermaid
graph TD
    A["File list generation"] --> B["Pool creation"]
    B --> C["Worker processes"]
    C --> D["run_proc() execution"]
    D --> E["Parallel file processing"]
    E --> F["Synchronized output"]
    
    G["Input validation"] --> C
    H["Error handling"] --> D
```
**Multiprocessing Architecture**

The system automatically distributes files across worker processes, with each process handling a subset of documents based on file index modulo operations.

Sources: [pretrain_data/extract.py:50-55](), [pretrain_data/WikiExtractor.py:2932-3001]()

## Error Handling and Logging

The processing pipeline includes comprehensive error handling and logging mechanisms:

- **Template Processing Errors**: Tracked through recursion limits and error counters
- **File Processing Exceptions**: Individual file failures don't stop the entire pipeline  
- **Progress Reporting**: Regular status updates during long-running extractions
- **Memory Management**: Explicit cleanup of processed page data

The system maintains processing statistics including total pages processed, articles extracted, and error counts for monitoring pipeline health.

Sources: [pretrain_data/extract.py:44-47](), [pretrain_data/WikiExtractor.py:657-663]()

---

# Page: Entity Processing and Mapping

# Entity Processing and Mapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pretrain_data/create_anchor.py](pretrain_data/create_anchor.py)
- [pretrain_data/create_ids.py](pretrain_data/create_ids.py)
- [pretrain_data/utils.py](pretrain_data/utils.py)

</details>



This section covers the processing of entity mentions from annotated Wikipedia documents and their mapping to structured knowledge graph identifiers. The system transforms entity anchor text into Wikidata IDs and creates aligned token-entity sequences for model input. For initial Wikipedia text extraction and cleaning, see [Wikipedia Processing](#3.1). For the subsequent creation of training instances from these processed entities, see [Training Instance Creation](#3.3).

## Overview

The entity processing pipeline converts entity mentions embedded in Wikipedia text into structured representations that can be consumed by the ERNIE model. This involves three main stages:

1. **Anchor Extraction**: Identifying unique entity mentions from annotated documents
2. **Entity ID Mapping**: Resolving entity names to Wikidata identifiers via Wikipedia API
3. **Token-Entity Alignment**: Creating parallel sequences of tokens and entity IDs

## Entity Anchor Extraction

The system begins by extracting all unique entity anchor texts from the annotated Wikipedia documents produced by the extraction phase.

```mermaid
flowchart TD
    A["pretrain_data/ann/*"] --> B["get_all_anchors_name()"]
    B --> C["Parse [_map_] segments"]
    C --> D["Extract unique anchor names"]
    D --> E["all_anchors_name.json"]
    
    F["Document format:<br/>'text [_end_] anchor[_map_]entity [_end_] ...'"] --> C
```

**Entity Anchor Extraction Process**

The `get_all_anchors_name()` function processes annotated documents with the format `text [_end_] anchor[_map_]entity_name [_end_] ...`, where each `[_map_]` segment contains an anchor-to-entity mapping. The function extracts unique entity names and saves them to `all_anchors_name.json`.

Sources: [pretrain_data/utils.py:7-32]()

## Entity ID Mapping via Wikipedia API

Once unique anchors are extracted, the system queries the Wikipedia API to resolve entity names to Wikidata identifiers.

```mermaid
flowchart TD
    A["all_anchors_name.json"] --> B["create_anchor.py"]
    B --> C["Split into chunks<br/>(256 parallel processes)"]
    C --> D["Wikipedia API Query<br/>pageprops&ppprop=wikibase_item"]
    D --> E["Extract Wikibase ID"]
    E --> F["pretrain_data/anchor/*_anchor2id"]
    F --> G["aggregate_anchor2id()"]
    G --> H["anchor2id.txt"]
    
    I["Exception handling:<br/>Unknown entities → #UNK#"] --> E
```

**Wikipedia API Integration**

The mapping process queries the Wikipedia API endpoint `https://en.wikipedia.org/w/api.php?action=query&prop=pageprops&ppprop=wikibase_item&redirects=1&titles={entity_name}&format=json` to retrieve Wikidata identifiers. Entities that cannot be resolved are assigned the placeholder `#UNK#`.

| Component | Function | Output |
|-----------|----------|---------|
| `create_anchor.py` | Maps entity names to Wikidata IDs | Individual `*_anchor2id` files |
| `aggregate_anchor2id()` | Combines mapping files | Single `anchor2id.txt` file |
| API Query | Resolves entity names | Wikidata identifiers (Q-codes) |

Sources: [pretrain_data/create_anchor.py:17-29](), [pretrain_data/utils.py:34-41]()

## Tokenization with Entity Alignment

The core processing step aligns tokenized text with entity identifiers to create parallel sequences for model input.

```mermaid
flowchart TD
    A["pretrain_data/ann/*<br/>Annotated documents"] --> B["create_ids.py"]
    C["anchor2id.txt<br/>Entity mappings"] --> B
    D["ernie_base/vocab.txt<br/>BERT vocabulary"] --> B
    
    B --> E["FullTokenizer<br/>tokenization.py"]
    B --> F["Parse document segments"]
    F --> G["Split by 'sepsepsep' tokens"]
    G --> H["Align tokens with entities"]
    H --> I["pretrain_data/raw/*_token"]
    H --> J["pretrain_data/raw/*_entity"]
    
    K["Document structure:<br/>sentences → tokens → entity alignment"] --> F
```

**Token-Entity Alignment Process**

The alignment process operates on documents containing entity markers using the special token `sepsepsep` (converted to `sep_id` in the vocabulary). The system:

1. **Sentence Segmentation**: Uses NLTK's `sent_tokenize` to split documents into sentences
2. **Token Processing**: Applies `FullTokenizer` to convert text to token IDs
3. **Entity Mapping**: Maps anchor segments to entity IDs from `anchor2id.txt`
4. **Alignment**: Creates parallel token and entity sequences, advancing entity pointers at `sepsepsep` boundaries

```mermaid
flowchart TD
    A["Input: 'The [anchor] sepsepsep [next_anchor] sepsepsep text'"] --> B["Tokenize to IDs"]
    B --> C["Split by sep_id boundaries"]
    C --> D["Map anchors to entity IDs"]
    D --> E["Create parallel sequences"]
    
    F["tokens: [2019, 4121, ...]"] --> E
    G["entities: ['Q12345', 'Q67890', ...]"] --> E
    E --> H["Output: aligned token-entity pairs"]
```

**Data Structure Alignment**

| Processing Step | Token Sequence | Entity Sequence |
|----------------|----------------|-----------------|
| Input parsing | Raw text tokens | Anchor text segments |
| ID conversion | BERT token IDs | Wikidata entity IDs |
| Alignment | Skip `sep_id` tokens | Advance entity pointer at separators |
| Output format | `len(tokens) + token_ids` | `len(entities) + entity_ids` |

Sources: [pretrain_data/create_ids.py:34-96]()

## Output Data Structures

The processing pipeline generates structured output files containing parallel token and entity sequences.

```mermaid
flowchart TD
    A["Document with N sentences"] --> B["Process each sentence"]
    B --> C["Generate token sequence"]
    B --> D["Generate entity sequence"]
    
    C --> E["*_token file format:<br/>[num_sentences]<br/>[len_sent1] [token_ids...]<br/>[len_sent2] [token_ids...]"]
    D --> F["*_entity file format:<br/>[num_sentences]<br/>[len_sent1] [entity_ids...]<br/>[len_sent2] [entity_ids...]"]
    
    G["Multiprocessing:<br/>20 parallel chunks"] --> B
    H["Output directory:<br/>pretrain_data/raw/"] --> E
    H --> F
```

**File Format Specification**

Each processed document generates two aligned files:
- `*_token`: Contains sentence count followed by sentence lengths and token IDs
- `*_entity`: Contains sentence count followed by sentence lengths and entity IDs

The parallel structure ensures that `token[i]` corresponds to `entity[i]` in the aligned sequences, enabling the model to learn joint representations of text and entities.

Sources: [pretrain_data/create_ids.py:60-93]()

---

# Page: Training Instance Creation

# Training Instance Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/create_instances.py](code/create_instances.py)
- [code/merge.py](code/merge.py)
- [pretrain_data/create_insts.py](pretrain_data/create_insts.py)
- [pretrain_data/wiki_entity](pretrain_data/wiki_entity)
- [pretrain_data/wiki_token](pretrain_data/wiki_token)

</details>



This page documents the process of creating training instances for ERNIE pre-training from processed Wikipedia data. The system transforms tokenized text and entity sequences into training examples suitable for Masked Language Model (MLM), Next Sentence Prediction (NSP), and entity prediction tasks.

For information about preparing the input data (tokenization and entity mapping), see [Entity Processing and Mapping](#3.2). For details about the actual pre-training process using these instances, see [Pre-training](#4.1).

## Overview

The training instance creation system takes preprocessed Wikipedia documents containing tokenized text and mapped entity IDs, then generates training instances that combine three pre-training objectives:

- **Masked Language Model (MLM)**: Random tokens are masked for the model to predict
- **Next Sentence Prediction (NSP)**: Sentence pairs are created to train sentence relationship understanding  
- **Entity Prediction**: Entity mentions are incorporated alongside text tokens

The main entry point is `create_instances.py`, which processes document pairs to create multi-task training instances stored in binary format for efficient loading during training.

## Input Data Format

### Text and Entity Files

The system expects paired input files with `_token` and `_entity` suffixes containing parallel sequences:

**Token File Format** (`*_token`): Space-separated token IDs per line, with the first number indicating document structure
**Entity File Format** (`*_entity`): Corresponding entity IDs, with `#UNK#` for non-entity tokens and Wikidata QIDs for entities

Sources: [pretrain_data/wiki_token:1-1](), [pretrain_data/wiki_entity:1-1](), [code/create_instances.py:63-88]()

### Entity Mapping

Entity IDs are resolved using the entity-to-ID mapping file:

```
kg_embed/entity2id.txt
```

This file maps Wikidata entity identifiers (e.g., `Q123`) to integer indices used during training.

Sources: [code/create_instances.py:50-60]()

## Training Instance Creation Process

```mermaid
graph TD
    TokenFile["Token File (_token)"] --> DocumentLoader["Document Loader"]
    EntityFile["Entity File (_entity)"] --> DocumentLoader
    EntityMapping["kg_embed/entity2id.txt"] --> EntityResolver["Entity ID Resolver"]
    
    DocumentLoader --> DocumentPairs["Document Pair Generator"]
    EntityResolver --> DocumentPairs
    
    DocumentPairs --> SequencePair["Sequence Pair Creation"]
    SequencePair --> MLMask["MLM Masking"]
    MLMask --> Formatting["Instance Formatting"]
    Formatting --> BinaryOutput["Binary Dataset (.bin/.idx)"]
    
    subgraph "create_instances_from_document"
        SequencePair
        MLMask
        Formatting
    end
```

**Training Instance Creation Pipeline**

The process involves several key steps handled by the main functions:

Sources: [code/create_instances.py:44-101](), [code/create_instances.py:109-210]()

### Document Pair Generation

Documents are processed to create sequence pairs for NSP training:

- **Consecutive pairs**: Adjacent segments from the same document (50% of instances)
- **Random pairs**: Segments from different random documents (50% of instances)

The `is_random_next` flag indicates whether a pair represents a natural continuation or a random combination.

Sources: [code/create_instances.py:140-169]()

### Sequence Construction

Each training instance combines two text segments with special tokens:

```
[CLS] tokens_a [SEP] tokens_b [SEP]
```

Corresponding entity sequences maintain alignment:

```
[-1] entity_a [-1] entity_b [-1]
```

Where `-1` indicates non-entity positions (special tokens).

Sources: [code/create_instances.py:175-179]()

### MLM Masking Strategy

The `create_masked_lm_predictions` function implements BERT-style masking:

- **15% of tokens** are selected for masking (excluding `[CLS]` and `[SEP]`)
- **80%** of selected tokens → `[MASK]` token (ID 103)
- **10%** remain unchanged  
- **10%** replaced with random vocabulary tokens

Sources: [code/create_instances.py:211-248]()

## Training Instance Structure

```mermaid
graph LR
    subgraph "Training Instance Components"
        InputIDs["input_ids"]
        InputMask["input_mask"] 
        SegmentIDs["segment_ids"]
        MLMLabels["masked_lm_labels"]
        EntityIDs["entity"]
        EntityMask["entity_mask"]
        NSPLabel["next_sentence_label"]
    end
    
    InputIDs --> Concatenated["Flattened Tensor"]
    InputMask --> Concatenated
    SegmentIDs --> Concatenated  
    MLMLabels --> Concatenated
    EntityIDs --> Concatenated
    EntityMask --> Concatenated
    NSPLabel --> Concatenated
    
    Concatenated --> IndexedDataset["IndexedDataset.add_item()"]
```

**Training Instance Tensor Structure**

Each training instance is stored as a single concatenated tensor containing:

| Component | Description | Size |
|-----------|-------------|------|
| `input_ids` | Tokenized text sequence | `max_seq_length` |
| `input_mask` | Attention mask (1=valid, 0=padding) | `max_seq_length` |
| `segment_ids` | Segment identification (0=first, 1=second) | `max_seq_length` |
| `masked_lm_labels` | MLM targets (-1=not masked) | `max_seq_length` |
| `entity` | Entity ID sequence (-1=non-entity) | `max_seq_length` |
| `entity_mask` | Entity attention mask | `max_seq_length` |
| `next_sentence_label` | NSP target (0=consecutive, 1=random) | 1 |

Sources: [code/create_instances.py:185-204]()

### Entity Filtering

Training instances require a minimum of 5 valid entities to be included in the dataset:

```python
if len([x for x in entity if x > -1]) >= 5:
    ds.add_item(torch.IntTensor(...))
```

This ensures each instance provides meaningful entity prediction signals.

Sources: [code/create_instances.py:203-204]()

## Parallel Processing and Output

### Batch Processing

The `create_insts.py` script orchestrates parallel instance creation:

```mermaid
graph TD
    InputFiles["pretrain_data/raw/*"] --> FileList["File List Generation"]
    FileList --> ParallelPool["Multiprocessing Pool"]
    
    subgraph "Worker Processes"
        Worker1["create_instances.py"]
        Worker2["create_instances.py"] 
        WorkerN["create_instances.py"]
    end
    
    ParallelPool --> Worker1
    ParallelPool --> Worker2
    ParallelPool --> WorkerN
    
    Worker1 --> OutputFiles1["pretrain_data/data/*.bin"]
    Worker2 --> OutputFiles2["pretrain_data/data/*.bin"]
    WorkerN --> OutputFilesN["pretrain_data/data/*.bin"]
    
    OutputFiles1 --> MergeScript["merge.py"]
    OutputFiles2 --> MergeScript
    OutputFilesN --> MergeScript
    
    MergeScript --> FinalDataset["pretrain_data/merge.bin/.idx"]
```

**Parallel Processing Pipeline**

The system processes multiple document files concurrently, with each worker handling a subset of the input files.

Sources: [pretrain_data/create_insts.py:16-32]()

### Dataset Merging

Individual binary datasets are combined using `merge.py`:

```python
builder = indexed_dataset.IndexedDatasetBuilder('pretrain_data/merge.bin')
for filename in os.listdir("pretrain_data/data"):
    if filename[-4:] == '.bin':
        builder.merge_file_("pretrain_data/data/"+filename[:-4])
```

This creates a single large dataset file for training.

Sources: [code/merge.py:4-8]()

## Configuration Parameters

Key parameters control the instance creation process:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `max_seq_length` | 128 | Maximum sequence length including special tokens |
| `max_predictions_per_seq` | 20 | Maximum number of masked tokens per sequence |
| `masked_lm_prob` | 0.15 | Probability of masking each token |
| `short_seq_prob` | 0.1 | Probability of creating shorter sequences |
| `dupe_factor` | 10 | Number of times to duplicate input with different masks |

The duplication factor allows creating multiple masked versions of the same input text, increasing training data diversity.

Sources: [code/create_instances.py:18-30](), [code/create_instances.py:94-98]()

## Usage Example

To create training instances from processed Wikipedia data:

```bash
python3 code/create_instances.py \
    --input_file_prefix pretrain_data/raw/wiki_00 \
    --output_file pretrain_data/data/wiki_00 \
    --vocab_file ernie_base/vocab.txt \
    --max_seq_length 256 \
    --max_predictions_per_seq 40 \
    --dupe_factor 1
```

For parallel processing across multiple files:

```bash
python3 pretrain_data/create_insts.py 8  # Use 8 worker processes
```

Finally, merge all created datasets:

```bash
python3 code/merge.py
```

Sources: [pretrain_data/create_insts.py:21-22](), [code/merge.py:1-8]()

---

# Page: Training and Fine-tuning

# Training and Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [code/run_tacred.py](code/run_tacred.py)

</details>



This document covers the training and fine-tuning processes for ERNIE models, including pre-training from scratch and adapting pre-trained models for downstream tasks. The training system supports both knowledge-enhanced pre-training and task-specific fine-tuning across multiple domains including relation classification and entity typing.

For detailed pre-training procedures, see [Pre-training](#4.1). For task-specific fine-tuning guides, see [Relation Classification](#4.2) and [Entity Typing](#4.3).

## Training Overview

The ERNIE training system consists of two main phases: pre-training on Wikipedia data with knowledge graph integration, and fine-tuning on downstream tasks. The system uses a unified architecture based on knowledge-enhanced BERT models that can be adapted for various natural language understanding tasks.

### Training Process Flow

```mermaid
graph TD
    A[pretrain_data] --> B["run_pretrain.py"]
    B --> C["ERNIE Base Model"]
    
    D[task_datasets] --> E["Task-specific Scripts"]
    C --> E
    
    E --> F["run_tacred.py"]
    E --> G["run_fewrel.py"] 
    E --> H["run_typing.py"]
    
    I["kg_embed/entity2vec.vec"] --> B
    I --> F
    I --> G
    I --> H
    
    J["kg_embed/entity2id.txt"] --> B
    J --> F
    J --> G
    J --> H
    
    F --> K["TACRED Fine-tuned Model"]
    G --> L["FewRel Fine-tuned Model"]
    H --> M["Entity Typing Fine-tuned Model"]
    
    N["BertForPreTraining"] --> B
    O["BertForSequenceClassification"] --> F
    O --> G
    P["BertForEntityTyping"] --> H
```

Sources: [README.md:72-76](), [README.md:106-136](), [code/run_tacred.py:444-446]()

## Core Training Components

The training system is built around several key components that handle model architecture, optimization, and data processing with entity integration.

### Model Architecture Components

| Component | Purpose | Used In |
|-----------|---------|---------|
| `BertForPreTraining` | Handles MLM, NSP, and entity prediction | Pre-training |
| `BertForSequenceClassification` | Sequence classification tasks | Relation classification |
| `BertForEntityTyping` | Entity type classification | Entity typing tasks |
| `BertTokenizer` | Entity-aware tokenization | All training scripts |
| `BertAdam` | BERT-specific optimizer | All training scripts |

### Entity Integration Components

```mermaid
graph LR
    A["kg_embed/entity2id.txt"] --> B["Entity ID Mapping"]
    C["kg_embed/entity2vec.vec"] --> D["Entity Embeddings"]
    
    B --> E["convert_examples_to_features()"]
    D --> F["torch.nn.Embedding.from_pretrained()"]
    
    E --> G["input_ent"]
    E --> H["ent_mask"]
    F --> I["Entity Embedding Layer"]
    
    G --> I
    H --> I
    I --> J["ERNIE Model Forward Pass"]
```

Sources: [code/run_tacred.py:140-145](), [code/run_tacred.py:504-514](), [code/run_tacred.py:541-542]()

## Training Workflow Architecture

The training workflow follows a consistent pattern across all tasks, with specific adaptations for different downstream applications.

### Common Training Pipeline

```mermaid
graph TD
    A["Raw Data"] --> B["DataProcessor"]
    B --> C["InputExample"]
    C --> D["convert_examples_to_features()"]
    
    E["BertTokenizer"] --> D
    F["entity2id.txt"] --> D
    D --> G["InputFeatures"]
    
    G --> H["TensorDataset"]
    H --> I["DataLoader"]
    
    J["entity2vec.vec"] --> K["torch.nn.Embedding"]
    K --> L["Entity Embedding Layer"]
    
    M["BertModel"] --> N["Task-specific Head"]
    L --> M
    I --> O["Training Loop"]
    N --> O
    
    P["BertAdam"] --> O
    O --> Q["Model Checkpoints"]
```

Sources: [code/run_tacred.py:134-282](), [code/run_tacred.py:519-530](), [code/run_tacred.py:535-567]()

### Training Configuration

The training system supports extensive configuration through command-line arguments that control model behavior, optimization parameters, and hardware utilization.

| Parameter Category | Key Parameters | Purpose |
|-------------------|----------------|---------|
| Model Configuration | `--ernie_model`, `--max_seq_length` | Model selection and input constraints |
| Training Control | `--num_train_epochs`, `--train_batch_size`, `--learning_rate` | Training dynamics |
| Optimization | `--fp16`, `--gradient_accumulation_steps`, `--warmup_proportion` | Performance and stability |
| Entity Processing | `--threshold` | Entity confidence filtering |
| Hardware | `--local_rank`, `--no_cuda` | Distributed and GPU settings |

Sources: [README.md:109-136](), [code/run_tacred.py:315-391]()

## Fine-tuning Process Architecture

Fine-tuning adapts the pre-trained ERNIE model for specific downstream tasks through task-specific model heads and training procedures.

### Task-Specific Model Heads

```mermaid
graph TB
    A["ERNIE Base Model"] --> B["BertPooler"]
    B --> C["Task-specific Classification Head"]
    
    C --> D["Relation Classification<br/>BertForSequenceClassification"]
    C --> E["Entity Typing<br/>BertForEntityTyping"]
    
    F["Entity Embeddings<br/>entity2vec.vec"] --> A
    G["Entity Masks<br/>ent_mask"] --> A
    H["Input Entities<br/>input_ent"] --> A
    
    I["Cross-entropy Loss"] --> D
    I --> E
    
    J["BertAdam Optimizer"] --> K["Parameter Updates"]
    K --> A
    K --> C
```

Sources: [code/run_tacred.py:444-446](), [code/run_tacred.py:461-492]()

### Fine-tuning Data Processing

The fine-tuning process requires specialized data processing to handle entity annotations and task-specific input formats.

```mermaid
graph LR
    A["Task Dataset"] --> B["Task DataProcessor"]
    B --> C["Entity Annotation<br/>TAGME Integration"]
    
    C --> D["Entity Position Extraction"]
    D --> E["Entity Marking<br/># entity # $ entity $"]
    
    E --> F["BertTokenizer.tokenize()"]
    F --> G["Token Sequences"]
    F --> H["Entity Sequences"]
    
    I["Confidence Threshold<br/>--threshold"] --> J["Entity Filtering"]
    H --> J
    J --> K["Filtered Entity Features"]
    
    G --> L["InputFeatures"]
    K --> L
    L --> M["Training Batch"]
```

Sources: [code/run_tacred.py:134-282](), [code/run_tacred.py:157-175](), [code/run_tacred.py:162-174]()

## Training Execution and Monitoring

The training system provides comprehensive monitoring and checkpointing capabilities for managing long-running training processes.

### Training Loop Implementation

The core training loop handles mixed precision training, gradient accumulation, and learning rate scheduling with entity-aware forward passes.

Key training components:
- **Entity Embedding Integration**: `embed(input_ent+1).to(device)` at [code/run_tacred.py:541]()
- **Mixed Precision Support**: Conditional `.half()` conversion for entity embeddings at [code/run_tacred.py:542]()
- **Gradient Accumulation**: Configurable accumulation steps at [code/run_tacred.py:545-546]()
- **Learning Rate Scheduling**: Warmup linear scheduling at [code/run_tacred.py:559-561]()
- **Model Checkpointing**: Per-epoch model saving at [code/run_tacred.py:566-567]()

### Hardware Optimization

The training system supports distributed training and mixed precision optimization:

- **Distributed Training**: Multi-GPU support with `DistributedDataParallel` at [code/run_tacred.py:451-456]()
- **Mixed Precision**: FP16 training with APEX integration at [code/run_tacred.py:447-448](), [code/run_tacred.py:472-486]()
- **Memory Efficiency**: Entity embedding loading and management at [code/run_tacred.py:502-514]()

Sources: [code/run_tacred.py:535-572](), [code/run_tacred.py:447-458](), [code/run_tacred.py:472-492]()

---

# Page: Pre-training

# Pre-training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [code/create_instances.py](code/create_instances.py)
- [pretrain_data/wiki_entity](pretrain_data/wiki_entity)
- [pretrain_data/wiki_token](pretrain_data/wiki_token)

</details>



This document covers the pre-training process for ERNIE models, including training objectives, data format, and the training procedure that integrates both textual and entity knowledge. For information about preparing the training data, see [Data Preparation Pipeline](#3). For details about the core model architecture, see [Knowledge-Enhanced BERT Model](#2.1).

## Overview

ERNIE pre-training extends BERT's pre-training with entity-aware objectives, combining masked language modeling (MLM), next sentence prediction (NSP), and entity prediction tasks. The process uses Wikipedia text enhanced with entity annotations to create knowledge-aware representations.

## Training Objectives

ERNIE employs three pre-training objectives that work together to learn both linguistic and entity knowledge:

```mermaid
graph TD
    A["Input: Text + Entities"] --> B["Masked Language Modeling (MLM)"]
    A --> C["Next Sentence Prediction (NSP)"]
    A --> D["Entity Prediction"]
    
    B --> E["Token-level Loss"]
    C --> F["Sentence-level Loss"]
    D --> G["Entity-level Loss"]
    
    E --> H["Combined Pre-training Loss"]
    F --> H
    G --> H
    
    H --> I["Updated Model Parameters"]
```

**Training Objectives:**

| Objective | Purpose | Implementation |
|-----------|---------|----------------|
| Masked Language Modeling | Learn contextual word representations | Mask 15% of input tokens, predict original tokens |
| Next Sentence Prediction | Learn sentence-level relationships | Predict if sentence B follows sentence A |
| Entity Prediction | Learn entity-aware representations | Predict masked entities using entity embeddings |

Sources: [README.md:72-78](), [code/create_instances.py:32-43]()

## Pre-training Data Format

The pre-training uses specially formatted instances that combine textual tokens with entity information:

```mermaid
graph LR
    A["Training Instance"] --> B["input_ids: [CLS] tokens [SEP] tokens [SEP]"]
    A --> C["entity_ids: [-1] entities [-1] entities [-1]"]
    A --> D["input_mask: [1,1,1...0,0,0]"]
    A --> E["segment_ids: [0,0,0...1,1,1]"]
    A --> F["masked_lm_labels: [-1,-1,token_id,-1...]"]
    A --> G["entity_mask: [0,1,1...0,0,0]"]
    A --> H["next_sentence_label: 0 or 1"]
```

The training instances include entity information aligned with text tokens, where `-1` indicates no entity and positive integers map to entity IDs from `kg_embed/entity2id.txt`.

Sources: [code/create_instances.py:175-204]()

## Training Instance Creation

The `create_instances.py` script transforms processed text and entity files into training instances:

```mermaid
graph TD
    A["pretrain_data/raw/*_token"] --> B["create_instances.py"]
    C["pretrain_data/raw/*_entity"] --> B
    D["kg_embed/entity2id.txt"] --> B
    
    B --> E["Document Chunking"]
    E --> F["Sentence Pair Creation"]
    F --> G["Masked LM Generation"]
    G --> H["Entity Alignment"]
    H --> I["Binary Training Files"]
    
    J["IndexedDatasetBuilder"] --> I
    K["TrainingInstance Class"] --> F
```

**Key Components:**

- **`TrainingInstance`**: Container class for training data with tokens, segments, and masking information
- **`create_masked_lm_predictions()`**: Implements 15% masking strategy (80% [MASK], 10% unchanged, 10% random)
- **`truncate_seq_pair()`**: Ensures sequence pairs fit within `max_seq_length` constraints
- **Entity mapping**: Converts entity mentions to numeric IDs using `kg_embed/entity2id.txt`

Sources: [code/create_instances.py:35-43](), [code/create_instances.py:211-248]()

## Pre-training Execution

The pre-training process is executed via `run_pretrain.py` with the following data flow:

```mermaid
graph TD
    A["pretrain_data/merge/"] --> B["run_pretrain.py"]
    C["ernie_base/ (initial model)"] --> B
    D["kg_embed/entity2vec.vec"] --> B
    
    B --> E["BertForPreTraining Model"]
    E --> F["Forward Pass"]
    F --> G["Loss Calculation"]
    G --> H["Backward Pass"]
    H --> I["Parameter Update"]
    
    I --> J["Model Checkpoints"]
    I --> K["Training Logs"]
    
    L["BertAdam Optimizer"] --> H
    M["Learning Rate Scheduler"] --> H
```

**Training Configuration:**
- **Hardware**: 8 NVIDIA-2080Ti GPUs recommended
- **Batch Size**: 32 instances per GPU (256 total)
- **Sequence Length**: 256 tokens maximum
- **Training Time**: Approximately 1 day for 1 epoch
- **Mixed Precision**: FP16 with loss scaling

Sources: [README.md:75-78]()

## Entity Integration During Training

ERNIE integrates entity knowledge through dual pathways that process both textual and entity information:

```mermaid
graph TD
    A["Text Tokens"] --> B["BertEmbeddings"]
    C["Entity IDs"] --> D["Entity Lookup"]
    E["kg_embed/entity2vec.vec"] --> D
    
    D --> F["Entity Embeddings (100d)"]
    B --> G["Token Embeddings (768d)"]
    
    F --> H["Entity Attention Layers"]
    G --> I["Text Attention Layers"]
    
    H --> J["Combined Representations"]
    I --> J
    
    J --> K["MLM Head"]
    J --> L["NSP Head"]
    J --> M["Entity Prediction Head"]
```

**Entity Processing Details:**
- **Entity Masking**: Entities marked with `-1` are ignored during training
- **Entity Continuity**: Consecutive identical entities are marked as `-1` except the first occurrence
- **Minimum Entity Threshold**: Training instances require at least 5 valid entities
- **Entity Embeddings**: Pre-trained 100-dimensional vectors from knowledge graph

Sources: [code/create_instances.py:74-85](), [code/create_instances.py:203-204]()

## Model Output and Checkpointing

The pre-training process generates several outputs for downstream usage:

| Output Type | Location | Purpose |
|-------------|----------|---------|
| Model Checkpoints | `pretrain_out/` | Saved model parameters and optimizer state |
| Training Logs | `pretrain_out/` | Loss curves and training metrics |
| Entity Mappings | `kg_embed/entity2id.txt` | Entity ID to name mappings |
| Vocabulary | `vocab.txt` | Token to ID mappings |

The final pre-trained model can be used for fine-tuning on downstream tasks or deployed for inference with entity-aware capabilities.

Sources: [README.md:75-78](), [README.md:88-92]()

---

# Page: Relation Classification

# Relation Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/run_fewrel.py](code/run_fewrel.py)
- [code/run_tacred.py](code/run_tacred.py)

</details>



This section covers fine-tuning ERNIE models on relation classification tasks. The system provides specialized training scripts for two main relation classification datasets: TACRED and FewRel. Both implementations use the knowledge-enhanced BERT architecture with entity-aware processing to classify semantic relationships between entity pairs in text.

For information about pre-training ERNIE models, see [Pre-training](#4.1). For evaluation procedures, see [Relation Classification Evaluation](#5.1).

## Data Processing Pipeline

The relation classification system transforms raw text with entity annotations into structured training examples through a multi-stage pipeline:

```mermaid
graph TD
    A["Raw JSON Data"] --> B["TacredProcessor._create_examples()"]
    A --> C["FewrelProcessor._create_examples()"]
    
    B --> D["InputExample Objects"]
    C --> D
    
    D --> E["convert_examples_to_features()"]
    
    F["kg_embed/entity2id.txt"] --> E
    G["Entity Marking Strategy"] --> E
    
    E --> H["InputFeatures Objects"]
    
    H --> I["TensorDataset Creation"]
    
    J["kg_embed/entity2vec.vec"] --> K["Entity Embedding Lookup"]
    
    I --> L["DataLoader for Training"]
    K --> L
```

**Data Processing Components**

The system uses specialized processor classes for each dataset:

| Dataset | Processor Class | Labels | Input Format |
|---------|----------------|--------|--------------|
| TACRED | `TacredProcessor` | 80 relation types | JSON with text, entities, annotations |
| FewRel | `FewrelProcessor` | 80 relation types | JSON with text, entity pairs |

Sources: [code/run_tacred.py:99-131](), [code/run_fewrel.py:98-129]()

## Entity Marking Strategy

The system implements a specialized entity marking approach to highlight head and tail entities in relation classification:

```mermaid
graph LR
    A["Original Text"] --> B["Entity Position Detection"]
    B --> C["Head Entity Marking"]
    B --> D["Tail Entity Marking"]
    
    C --> E["# head_entity #"]
    D --> F["$ tail_entity $"]
    
    E --> G["Modified Text"]
    F --> G
    
    G --> H["BertTokenizer.tokenize()"]
    
    I["Position Adjustment"] --> H
    J["Entity Alignment"] --> H
```

**Entity Marking Process**

1. **Position Detection**: Identifies head and tail entity positions in text
2. **Symbol Insertion**: Wraps entities with special markers (`#` for head, `$` for tail)
3. **Position Adjustment**: Updates entity positions after text modification
4. **Tokenization**: Processes marked text with entity-aware tokenization

The marking strategy ensures that entities are properly aligned during tokenization while providing clear signals to the model about which entities participate in the relation.

Sources: [code/run_tacred.py:147-175](), [code/run_fewrel.py:147-167]()

## Model Architecture and Features

The relation classification system leverages the knowledge-enhanced BERT architecture with specific adaptations:

```mermaid
graph TB
    subgraph "Input Processing"
        A["Marked Text Tokens"] --> E["BertTokenizer"]
        B["Entity Positions"] --> E
        C["entity2id.txt Lookup"] --> D["Entity ID Mapping"]
        D --> F["Entity Embeddings"]
    end
    
    subgraph "Model Core"
        E --> G["BertForSequenceClassification"]
        F --> G
        
        G --> H["BERT Encoder Layers"]
        H --> I["Entity Integration"]
        I --> J["Classification Head"]
    end
    
    subgraph "Training Features"
        K["input_ids"] --> G
        L["input_mask"] --> G
        M["segment_ids"] --> G
        N["input_ent"] --> G
        O["ent_mask"] --> G
    end
    
    J --> P["Relation Predictions"]
```

**Key Model Features**

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Entity Integration | `input_ent` and `ent_mask` | Incorporates entity embeddings |
| Sequence Classification | `BertForSequenceClassification` | Maps [CLS] token to relation labels |
| Entity Embeddings | 100-dimensional vectors | Knowledge graph entity representations |
| Special Tokens | `#` and `$` markers | Explicit entity boundary marking |

Sources: [code/run_tacred.py:70-76](), [code/run_tacred.py:444-446]()

## Training Configuration and Optimization

The training system provides comprehensive configuration options and optimization strategies:

```mermaid
graph TD
    subgraph "Optimizer Configuration"
        A["BertAdam Optimizer"] --> B["Parameter Groups"]
        B --> C["Weight Decay Group"]
        B --> D["No Decay Group"]
        
        E["Learning Rate Schedule"] --> F["warmup_linear()"]
        F --> G["Dynamic LR Adjustment"]
    end
    
    subgraph "Training Loop"
        H["Entity Embedding Lookup"] --> I["Forward Pass"]
        I --> J["Loss Calculation"]
        J --> K["Gradient Accumulation"]
        K --> L["Parameter Update"]
        L --> M["Model Checkpointing"]
    end
    
    subgraph "Entity Processing"
        N["embed(input_ent+1)"] --> O["Entity Vector Lookup"]
        O --> P["Half Precision Conversion"]
        P --> I
    end
```

**Training Parameters**

| Parameter | TACRED Default | FewRel Default | Description |
|-----------|----------------|----------------|-------------|
| `learning_rate` | 5e-5 | 5e-5 | Initial learning rate |
| `warmup_proportion` | 0.0 | 0.1 | Learning rate warmup |
| `num_train_epochs` | 3.0 | 3.0 | Training epochs |
| `train_batch_size` | 32 | 32 | Batch size |
| `max_seq_length` | 128 | 128 | Maximum sequence length |
| `threshold` | 0.3 | 0.3 | Entity confidence threshold |

**Optimization Features**

- **Parameter Exclusion**: Excludes specific entity layers from gradient updates
- **Mixed Precision**: Supports FP16 training for memory efficiency  
- **Gradient Accumulation**: Enables larger effective batch sizes
- **Distributed Training**: Supports multi-GPU training with proper synchronization

Sources: [code/run_tacred.py:460-492](), [code/run_fewrel.py:441-473]()

## Usage and Execution

The relation classification scripts provide command-line interfaces for training models:

**TACRED Training**
```bash
python run_tacred.py \
    --data_dir /path/to/tacred \
    --ernie_model /path/to/pretrained/model \
    --output_dir /path/to/output \
    --do_train \
    --max_seq_length 128 \
    --train_batch_size 32 \
    --learning_rate 5e-5 \
    --num_train_epochs 3.0 \
    --threshold 0.3
```

**FewRel Training**
```bash
python run_fewrel.py \
    --data_dir /path/to/fewrel \
    --ernie_model /path/to/pretrained/model \
    --output_dir /path/to/output \
    --do_train \
    --max_seq_length 128 \
    --train_batch_size 32 \
    --learning_rate 5e-5 \
    --num_train_epochs 3.0 \
    --threshold 0.3
```

**Required Files**
- `kg_embed/entity2id.txt`: Entity to ID mappings
- `kg_embed/entity2vec.vec`: Pre-trained entity embeddings
- Dataset files: `train.json`, `dev.json` in specified data directory

Sources: [code/run_tacred.py:312-427](), [code/run_fewrel.py:294-409]()

---

# Page: Entity Typing

# Entity Typing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/run_typing.py](code/run_typing.py)

</details>



This document covers the entity typing fine-tuning system in ERNIE, which enables classification of entity mentions into predefined semantic types. Entity typing is a fundamental natural language understanding task where the model learns to predict type labels (such as "person", "location", "organization") for entity mentions identified in text.

For information about the core Knowledge-Enhanced BERT model architecture, see [2.1](#2.1). For entity typing evaluation procedures and metrics, see [5.2](#5.2). For details on entity-aware tokenization, see [2.2](#2.2).

## Task Overview

Entity typing involves classifying entity mentions in context into a hierarchical type system. Unlike traditional named entity recognition which focuses on coarse-grained types, fine-grained entity typing systems typically handle hundreds of specific types organized in hierarchies (e.g., "person/artist/musician").

The ERNIE entity typing system supports:
- Multi-label classification (entities can have multiple types)
- Fine-grained type hierarchies with hundreds of labels
- Entity-aware contextual representations
- Integration with knowledge graph embeddings

**Sources:** [code/run_typing.py:47-146]()

## Data Processing Pipeline

The entity typing data processing pipeline transforms raw annotated text into model-ready features with integrated entity information.

### Data Format and Structure

```mermaid
graph TD
    A["JSON Input Files"] --> B["TypingProcessor"]
    B --> C["InputExample Objects"]
    C --> D["convert_examples_to_features"]
    D --> E["InputFeatures Objects"]
    
    F["entity2id.txt"] --> D
    G["entity2vec.vec"] --> H["Entity Embeddings"]
    H --> I["Training Loop"]
    E --> I
    
    subgraph "InputExample Structure"
        J["guid: Example ID"]
        K["text_a: (sentence, span_info)"]
        L["text_b: Entity candidates"]  
        M["label: Type labels list"]
    end
    
    subgraph "InputFeatures Structure"
        N["input_ids: Token IDs"]
        O["input_mask: Attention mask"]
        P["segment_ids: Sentence segments"]
        Q["input_ent: Entity IDs"]
        R["ent_mask: Entity attention mask"]
        S["labels: Multi-hot type vector"]
    end
    
    C --> J
    C --> K
    C --> L
    C --> M
    
    E --> N
    E --> O
    E --> P
    E --> Q
    E --> R
    E --> S
```

**Sources:** [code/run_typing.py:47-78](), [code/run_typing.py:101-147]()

### Entity Mention Processing

The system processes entity mentions through a sophisticated pipeline that handles span identification, entity linking, and feature creation:

```mermaid
graph TD
    A["Raw Sentence"] --> B["Span Marking"]
    B --> C["Text Modification"]
    C --> D["Entity-aware Tokenization"]
    D --> E["Entity Linking"]
    E --> F["Feature Tensor Creation"]
    
    subgraph "Span Processing"
        G["Original: 'John works at Google'"]
        H["Marked: 'John works at 。 Google 。'"]
        I["Span: [start_pos, end_pos]"]
    end
    
    subgraph "Dual Tokenization"
        J["BertTokenizer_label"]
        K["BertTokenizer"]
        L["Entity Position Tracking"]
    end
    
    subgraph "Entity Integration"
        M["entity2id Lookup"]
        N["Entity Embedding Retrieval"]
        O["Entity Mask Creation"]
    end
    
    A --> G
    G --> H
    H --> I
    
    D --> J
    D --> K
    D --> L
    
    E --> M
    M --> N
    N --> O
```

**Sources:** [code/run_typing.py:149-262]()

## Model Architecture

The entity typing model extends the base BERT architecture with entity-specific components for fine-grained type classification.

### BertForEntityTyping Architecture

```mermaid
graph TB
    subgraph "Input Processing"
        A["input_ids"] --> B["BertEmbeddings"]
        C["input_ent"] --> D["Entity Embeddings"]
        E["ent_mask"] --> F["Entity Attention Control"]
    end
    
    subgraph "Core BERT Layers"
        B --> G["BertEncoder"]
        D --> G
        F --> G
        G --> H["Contextualized Representations"]
    end
    
    subgraph "Entity-Enhanced Processing"
        H --> I["Entity-aware Attention"]
        I --> J["Entity Feed-Forward"]
        J --> K["Combined Text-Entity Features"]
    end
    
    subgraph "Classification Head"
        K --> L["Dense Layer"]
        L --> M["Multi-label Classification"]
        M --> N["Type Probability Distribution"]
    end
    
    subgraph "Loss Computation"
        N --> O["BCEWithLogitsLoss"]
        P["Ground Truth Labels"] --> O
        O --> Q["Multi-label Loss"]
    end
```

**Sources:** [code/run_typing.py:35-39](), [code/run_typing.py:444-446]()

### Entity Embedding Integration

The system integrates pre-trained entity embeddings from the knowledge graph:

| Component | Dimension | Source | Purpose |
|-----------|-----------|---------|---------|
| Token Embeddings | 768 | BERT Vocabulary | Text representation |
| Entity Embeddings | 100 | `kg_embed/entity2vec.vec` | Knowledge graph features |
| Combined Features | 768 + 100 | Attention mechanism | Joint text-entity representation |

**Sources:** [code/run_typing.py:497-507]()

## Training Process

### Optimization Configuration

The training process uses specialized optimization strategies for entity typing:

```mermaid
graph TD
    A["BertAdam Optimizer"] --> B["Parameter Groups"]
    B --> C["Weight Decay Group"]
    B --> D["No Decay Group"]
    
    E["Learning Rate Schedule"] --> F["Warmup Linear"]
    F --> G["Dynamic LR Adjustment"]
    
    H["Gradient Accumulation"] --> I["Batch Processing"]
    I --> J["Backward Pass"]
    J --> K["Parameter Updates"]
    
    subgraph "Excluded Parameters"
        L["bert.encoder.layer.11.output.dense_ent"]
        M["bert.encoder.layer.11.output.LayerNorm_ent"]
    end
    
    subgraph "Training Configuration"
        N["Batch Size: 32"]
        O["Learning Rate: 5e-5"]
        P["Warmup: 10%"]
        Q["Epochs: 3"]
    end
```

**Sources:** [code/run_typing.py:460-493](), [code/run_typing.py:556-562]()

### Multi-label Loss Handling

The system handles multi-label classification with class imbalance considerations:

```python
# Multi-hot encoding for labels
labels = [0] * len(label_map)
for l in example.label:
    l = label_map[l]
    labels[l] = 1
```

**Sources:** [code/run_typing.py:241-244]()

## Usage and Configuration

### Command Line Interface

The `run_typing.py` script provides comprehensive configuration options:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--data_dir` | Required | Directory containing train.json, dev.json, test.json |
| `--ernie_model` | Required | Pre-trained ERNIE model path |
| `--output_dir` | Required | Output directory for checkpoints |
| `--max_seq_length` | 128 | Maximum input sequence length |
| `--train_batch_size` | 32 | Training batch size |
| `--learning_rate` | 5e-5 | Initial learning rate |
| `--num_train_epochs` | 3.0 | Number of training epochs |
| `--threshold` | 0.3 | Entity confidence threshold |

**Sources:** [code/run_typing.py:307-386]()

### Training Execution Flow

```mermaid
graph TD
    A["python run_typing.py"] --> B["Parse Arguments"]
    B --> C["Initialize TypingProcessor"]
    C --> D["Load Tokenizers"]
    D --> E["Process Training Data"]
    E --> F["Create Features"]
    F --> G["Load Entity Embeddings"]
    G --> H["Initialize BertForEntityTyping"]
    H --> I["Setup Optimizer"]
    I --> J["Training Loop"]
    J --> K["Save Checkpoints"]
    
    subgraph "Data Loading"
        L["train.json"]
        M["entity2id.txt"]
        N["entity2vec.vec"]
    end
    
    subgraph "Model Components"
        O["BertForEntityTyping"]
        P["BertTokenizer"]
        Q["BertTokenizer_label"]
    end
    
    L --> E
    M --> F
    N --> G
    
    O --> H
    P --> D
    Q --> D
```

**Sources:** [code/run_typing.py:307-574]()

### Multi-GPU and Mixed Precision Support

The system supports distributed training and mixed precision for large-scale experiments:

- **Distributed Training**: Uses `DistributedSampler` and `DistributedDataParallel`
- **Mixed Precision**: Supports FP16 training with dynamic loss scaling
- **Gradient Accumulation**: Configurable accumulation steps for effective large batch training

**Sources:** [code/run_typing.py:450-458](), [code/run_typing.py:472-492]()

---

# Page: Evaluation

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/eval_tacred.py](code/eval_tacred.py)
- [code/eval_typing.py](code/eval_typing.py)
- [code/score.py](code/score.py)

</details>



This page documents the evaluation system for ERNIE models on downstream knowledge-intensive tasks. The evaluation framework supports both relation classification and entity typing tasks, with specialized metrics and procedures for each task type.

For specific evaluation procedures, see [Relation Classification Evaluation](#5.1) and [Entity Typing Evaluation](#5.2). For information about training these models, see [Training and Fine-tuning](#4).

## Overview

The ERNIE evaluation system provides a comprehensive framework for assessing model performance on knowledge-enhanced natural language understanding tasks. The system supports evaluation of multiple model checkpoints across different datasets, with task-specific metrics and entity-aware input processing.

### Evaluation Architecture

```mermaid
graph TB
    subgraph "Model Checkpoints"
        A["pytorch_model.bin_1"]
        B["pytorch_model.bin_2"] 
        C["pytorch_model.bin_N"]
    end
    
    subgraph "Data Processing"
        D["TacredProcessor<br/>DataProcessor"]
        E["TypingProcessor<br/>DataProcessor"]
        F["convert_examples_to_features"]
    end
    
    subgraph "Entity Resources"
        G["kg_embed/entity2id.txt<br/>Entity ID mappings"]
        H["kg_embed/entity2vec.vec<br/>Entity embeddings"]
    end
    
    subgraph "Model Loading"
        I["BertForSequenceClassification<br/>Relation classification"]
        J["BertForEntityTyping<br/>Entity typing"]
    end
    
    subgraph "Evaluation Execution"
        K["eval_tacred.py<br/>TACRED evaluation"]
        L["eval_typing.py<br/>Entity typing evaluation"]
    end
    
    subgraph "Metrics & Output"
        M["eval_result<br/>P/R/F1 calculation"]
        N["loose_macro/loose_micro<br/>Multi-label metrics"]
        O["score.py<br/>External scoring utility"]
    end
    
    A --> I
    B --> I
    C --> I
    A --> J
    B --> J
    C --> J
    
    D --> F
    E --> F
    G --> F
    H --> F
    
    I --> K
    J --> L
    F --> K
    F --> L
    
    K --> M
    K --> O
    L --> N
    
    style K fill:#e1f5fe
    style L fill:#e1f5fe
    style M fill:#f3e5f5
    style N fill:#f3e5f5
```

**Evaluation System Architecture**: Shows the flow from model checkpoints through data processing to metrics calculation, highlighting the key evaluation scripts and their dependencies.

Sources: [code/eval_tacred.py:1-599](), [code/eval_typing.py:1-576](), [code/score.py:1-111]()

## Core Evaluation Components

### Data Processors

The evaluation system uses task-specific data processors that inherit from the `DataProcessor` base class:

| Component | Purpose | Input Format | Key Methods |
|-----------|---------|-------------|-------------|
| `TacredProcessor` | TACRED relation classification | JSON with text, entities, labels | `get_train_examples`, `get_dev_examples`, `get_test_examples` |
| `TypingProcessor` | Entity typing tasks | JSON with sentences, spans, type labels | `get_train_examples`, `get_dev_examples`, `get_test_examples` |

Both processors implement the `_create_examples` method to convert raw data into `InputExample` objects containing text, entity information, and labels.

Sources: [code/eval_tacred.py:79-137](), [code/eval_typing.py:80-152]()

### Feature Conversion

The `convert_examples_to_features` function transforms examples into model-ready features:

**Entity-Aware Feature Processing**:
```mermaid
graph LR
    subgraph "Input Processing"
        A["InputExample<br/>text_a, text_b, label"]
        B["Entity Mentions<br/>TACRED: h, t entities<br/>Typing: target span"]
    end
    
    subgraph "Entity Integration"
        C["Entity Marking<br/># entity # $ entity $"]
        D["Entity ID Lookup<br/>entity2id.txt"]
        E["Entity Embedding<br/>entity2vec.vec"]
    end
    
    subgraph "Tokenization"
        F["BertTokenizer.tokenize<br/>tokens + entities"]
        G["Token/Entity Alignment<br/>Adjust positions"]
    end
    
    subgraph "Feature Creation"
        H["InputFeatures<br/>input_ids, input_mask<br/>segment_ids, input_ent<br/>ent_mask, label_id"]
    end
    
    A --> C
    B --> C
    C --> F
    D --> H
    E --> H
    F --> G
    G --> H
    
    style C fill:#fff3e0
    style D fill:#fff3e0
    style E fill:#fff3e0
```

**Entity-Aware Feature Processing**: Illustrates how raw text and entity mentions are processed into model features with entity integration.

The feature conversion handles:
- **Entity marking**: Wrapping entities with special tokens (`# entity #`, `$ entity $`)
- **Position adjustment**: Updating entity positions after text modification
- **Entity embedding lookup**: Mapping entity mentions to embedding indices
- **Sequence truncation**: Maintaining entity alignment during length limits

Sources: [code/eval_tacred.py:140-277](), [code/eval_typing.py:155-272]()

### Model Loading and Inference

Both evaluation scripts support loading multiple model checkpoints and evaluating them on development and test sets:

```python
# Example from eval_tacred.py
filenames = os.listdir(args.output_dir)
filenames = [x for x in filenames if "pytorch_model.bin_" in x]

for x, mark in file_mark:
    model_state_dict = torch.load(output_model_file)
    model, _ = BertForSequenceClassification.from_pretrained(
        args.ernie_model, state_dict=model_state_dict, num_labels=len(label_list))
```

The evaluation loop processes batches with entity-enhanced inputs:
- Entity embeddings are loaded from `kg_embed/entity2vec.vec`
- Entity masks control attention to entity positions
- Models receive both token and entity representations

Sources: [code/eval_tacred.py:483-504](), [code/eval_typing.py:454-467]()

## Evaluation Metrics

### Relation Classification Metrics

The `eval_result` function computes standard classification metrics with special handling for the "NA" (no relation) class:

| Metric | Formula | Purpose |
|--------|---------|---------|
| Accuracy | `correct / total` | Overall correctness |
| Micro Precision | `correct_positive / pred_positive` | Precision excluding NA |
| Micro Recall | `correct_positive / gold_positive` | Recall excluding NA |
| Micro F1 | `2 * P * R / (P + R)` | Harmonic mean of P/R |

The evaluation specifically tracks:
- **Correct predictions**: Both gold and predicted labels match
- **Positive predictions**: Non-NA predictions
- **Gold positives**: Non-NA gold labels

Sources: [code/eval_tacred.py:305-336]()

### Entity Typing Metrics

Entity typing uses multi-label evaluation with loose matching:

**Loose Macro F1**: Averages precision/recall per example, then computes F1
**Loose Micro F1**: Computes precision/recall globally across all predictions

```python
def loose_micro(true, pred):
    num_predicted_labels = 0.
    num_true_labels = 0.
    num_correct_labels = 0.
    for true_labels, predicted_labels in zip(true, pred):
        num_predicted_labels += len(predicted_labels)
        num_true_labels += len(true_labels)
        num_correct_labels += len(set(predicted_labels).intersection(set(true_labels)))
```

Sources: [code/eval_typing.py:525-554]()

## Checkpoint Evaluation Workflow

Both evaluation scripts follow a standardized workflow for processing multiple model checkpoints:

```mermaid
graph TD
    subgraph "Initialization"
        A["Load Data Processors<br/>TacredProcessor/TypingProcessor"]
        B["Load Entity Resources<br/>entity2id.txt, entity2vec.vec"]
        C["Prepare Features<br/>convert_examples_to_features"]
    end
    
    subgraph "Checkpoint Processing"
        D["Discover Checkpoints<br/>pytorch_model.bin_*"]
        E["Load Model State<br/>torch.load"]
        F["Initialize Model<br/>BertForSequenceClassification<br/>BertForEntityTyping"]
    end
    
    subgraph "Evaluation Loop"
        G["Run Inference<br/>model.eval()"]
        H["Compute Predictions<br/>np.argmax(logits)"]
        I["Calculate Metrics<br/>eval_result/loose_macro"]
    end
    
    subgraph "Output Generation"
        J["Save Predictions<br/>*_pred_*.txt"]
        K["Save Gold Labels<br/>*_gold_*.txt"] 
        L["Save Results<br/>*_results_*.txt"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    I --> K
    I --> L
    
    style G fill:#e8f5e8
    style H fill:#e8f5e8
    style I fill:#f3e5f5
```

**Checkpoint Evaluation Workflow**: Shows the systematic process for evaluating multiple model checkpoints on both development and test sets.

Each checkpoint generates separate output files for development and test evaluation, enabling comprehensive performance analysis across training progression.

Sources: [code/eval_tacred.py:483-595](), [code/eval_typing.py:454-572]()

## External Scoring Utilities

The `score.py` utility provides an independent scoring mechanism for relation classification results:

- **Per-relation statistics**: Precision, recall, F1 for each relation type
- **Micro-averaged scores**: Overall performance across all relations
- **Verbose output**: Detailed breakdown by relation type
- **File-based evaluation**: Compares prediction and gold files line-by-line

This utility can be used independently of the main evaluation scripts for additional analysis or validation of results.

Sources: [code/score.py:1-111]()

---

# Page: Relation Classification Evaluation

# Relation Classification Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/eval_fewrel.py](code/eval_fewrel.py)
- [code/eval_tacred.py](code/eval_tacred.py)
- [code/score.py](code/score.py)

</details>



This document covers the evaluation procedures and metrics calculation for relation classification tasks in the ERNIE system. The evaluation framework supports both TACRED and FewRel datasets, providing comprehensive metrics including accuracy, precision, recall, and F1 scores.

For information about training relation classification models, see [Relation Classification](#4.2). For evaluation of other task types, see [Entity Typing Evaluation](#5.2).

## Overview

The relation classification evaluation system consists of two main evaluation scripts and a standalone scoring utility:

| Component | Purpose | Supported Datasets |
|-----------|---------|-------------------|
| `eval_tacred.py` | TACRED dataset evaluation | TACRED |
| `eval_fewrel.py` | FewRel dataset evaluation | FewRel |
| `score.py` | Standalone scoring utility | Any relation classification format |

## Evaluation Architecture

The evaluation system follows a standardized pipeline that processes model checkpoints, converts data to features, runs inference, and calculates metrics.

```mermaid
graph TD
    subgraph "Input Data"
        A["dev.json"] 
        B["test.json"]
        C["train.json"]
    end
    
    subgraph "Model Checkpoints"
        D["pytorch_model.bin_*"]
    end
    
    subgraph "Entity Resources"
        E["kg_embed/entity2id.txt"]
        F["kg_embed/entity2vec.vec"]
    end
    
    subgraph "Data Processing"
        G["TacredProcessor"]
        H["FewrelProcessor"]
        I["convert_examples_to_features"]
    end
    
    subgraph "Model Components"
        J["BertForSequenceClassification"]
        K["BertTokenizer"]
        L["Entity Embeddings"]
    end
    
    subgraph "Evaluation Engine"
        M["Model Inference"]
        N["Metrics Calculation"]
        O["Results Output"]
    end
    
    A --> G
    B --> G
    C --> G
    A --> H
    B --> H
    C --> H
    
    G --> I
    H --> I
    E --> I
    
    D --> J
    F --> L
    
    I --> M
    J --> M
    K --> M
    L --> M
    
    M --> N
    N --> O
```

Sources: [code/eval_tacred.py:1-599](), [code/eval_fewrel.py:1-535]()

## Data Processing Pipeline

The evaluation system processes relation classification data through several standardized stages, converting raw examples into model-ready features.

### Input Example Structure

The `InputExample` class represents a single relation classification instance:

```mermaid
graph LR
    subgraph "InputExample"
        A["guid: Unique identifier"]
        B["text_a: (text, entities)"]
        C["text_b: Additional context"]
        D["label: Relation label"]
    end
    
    subgraph "Entity Representation"
        E["text: Raw sentence"]
        F["entities: [(start, end, type)]"]
    end
    
    B --> E
    B --> F
```

Sources: [code/eval_tacred.py:46-64](), [code/eval_fewrel.py:45-63]()

### Feature Conversion Process

The `convert_examples_to_features` function transforms examples into model inputs with entity integration:

```mermaid
graph TD
    subgraph "Entity Marking"
        A["Raw Text"] --> B["Entity Insertion"]
        B --> C["# head_entity #"]
        B --> D["$ tail_entity $"]
    end
    
    subgraph "Tokenization"
        C --> E["BertTokenizer.tokenize"]
        D --> E
        E --> F["tokens_a"]
        E --> G["entities_a"]
    end
    
    subgraph "Feature Creation"
        F --> H["input_ids"]
        G --> I["input_ent"]
        G --> J["ent_mask"]
        K["Padding"] --> H
        K --> I
        K --> J
        L["segment_ids"] 
        M["input_mask"]
    end
    
    subgraph "Entity Mapping"
        N["entity2id.txt"] --> I
        O["Entity ID Lookup"] --> I
    end
    
    H --> P["InputFeatures"]
    I --> P
    J --> P
    L --> P
    M --> P
```

Sources: [code/eval_tacred.py:140-277](), [code/eval_fewrel.py:139-268]()

## Dataset-Specific Processors

### TACRED Processor

The `TacredProcessor` handles TACRED dataset format with 42 relation classes:

| Method | Purpose | Input Format |
|--------|---------|--------------|
| `get_train_examples` | Load training data | `train.json` |
| `get_dev_examples` | Load development data | `dev.json` |
| `get_test_examples` | Load test data | `test.json` |
| `_create_examples` | Convert JSON to examples | JSON list |

Sources: [code/eval_tacred.py:100-137]()

### FewRel Processor

The `FewrelProcessor` handles FewRel dataset format with 80 relation classes:

| Method | Purpose | Differences from TACRED |
|--------|---------|-------------------------|
| `_create_examples` | Convert JSON to examples | No `text_b` annotation field |
| Feature conversion | Entity positioning | Direct head/tail entity marking |

Sources: [code/eval_fewrel.py:98-136]()

## Model Evaluation Engine

The evaluation engine loads trained model checkpoints and performs inference on both development and test sets.

### Checkpoint Processing

```mermaid
graph TD
    subgraph "Checkpoint Discovery"
        A["os.listdir(output_dir)"] --> B["Filter pytorch_model.bin_*"]
        B --> C["Create file_mark pairs"]
        C --> D["(filename, is_dev_set)"]
    end
    
    subgraph "Model Loading"
        E["torch.load(checkpoint)"] --> F["model_state_dict"]
        F --> G["BertForSequenceClassification.from_pretrained"]
        G --> H["Loaded Model"]
    end
    
    subgraph "Evaluation Loop"
        H --> I["Dev Set Evaluation"]
        H --> J["Test Set Evaluation"]
        I --> K["Results Generation"]
        J --> K
    end
    
    D --> E
```

Sources: [code/eval_tacred.py:483-499](), [code/eval_fewrel.py:436-452]()

### Inference Process

The model inference combines text tokens with entity embeddings:

```mermaid
graph LR
    subgraph "Input Preparation"
        A["input_ids"] 
        B["input_ent"]
        C["ent_mask"]
        D["segment_ids"]
        E["input_mask"]
    end
    
    subgraph "Entity Embedding"
        F["embed(input_ent+1)"] 
        G["Entity Vectors"]
    end
    
    subgraph "Model Forward"
        H["BertForSequenceClassification"]
        I["Logits Output"]
        J["Loss Calculation"]
    end
    
    A --> H
    B --> F
    F --> G
    G --> H
    C --> H
    D --> H
    E --> H
    
    H --> I
    H --> J
```

Sources: [code/eval_tacred.py:550-577](), [code/eval_fewrel.py:494-518]()

## Metrics Calculation

### TACRED Metrics

The `eval_result` function calculates comprehensive metrics for TACRED evaluation:

| Metric | Formula | Purpose |
|--------|---------|---------|
| Accuracy | `correct / total` | Overall classification accuracy |
| Micro Precision | `correct_positive / pred_positive` | Precision excluding NA relations |
| Micro Recall | `correct_positive / gold_positive` | Recall excluding NA relations |
| Micro F1 | `2 * P * R / (P + R)` | Harmonic mean of precision and recall |

```mermaid
graph TD
    subgraph "Prediction Analysis"
        A["Gold Labels"] --> B["Prediction Comparison"]
        C["Predicted Labels"] --> B
        B --> D["Correct Classifications"]
        B --> E["Positive Predictions"]
        B --> F["Gold Positives"]
    end
    
    subgraph "Metric Calculation"
        D --> G["Accuracy"]
        D --> H["Micro Precision"]
        D --> I["Micro Recall"]
        E --> H
        F --> I
        H --> J["Micro F1"]
        I --> J
    end
    
    subgraph "NA Handling"
        K["NA Label Index"] --> B
        L["Exclude NA Relations"] --> H
        L --> I
    end
```

Sources: [code/eval_tacred.py:305-336]()

### FewRel Metrics

FewRel evaluation uses simpler accuracy-based metrics:

| Metric | Calculation | Implementation |
|--------|-------------|----------------|
| Accuracy | `np.sum(outputs == labels)` | Simple classification accuracy |
| Loss | `tmp_eval_loss.mean().item()` | Average cross-entropy loss |

Sources: [code/eval_fewrel.py:289-291]()

## Standalone Scoring Utility

The `score.py` script provides independent metrics calculation for any relation classification predictions:

### Scoring Function

```mermaid
graph TD
    subgraph "Input Processing"
        A["Gold File"] --> B["Gold Labels List"]
        C["Prediction File"] --> D["Predicted Labels List"]
    end
    
    subgraph "Relation Analysis"
        E["Counter Objects"]
        F["correct_by_relation"]
        G["guessed_by_relation"] 
        H["gold_by_relation"]
    end
    
    subgraph "Score Calculation"
        I["Per-relation Metrics"]
        J["Micro-averaged Metrics"]
        K["Verbose Output"]
    end
    
    B --> E
    D --> E
    E --> F
    E --> G
    E --> H
    
    F --> I
    G --> I
    H --> I
    I --> J
    J --> K
```

### Relation-Specific Logic

The scoring handles different relation prediction scenarios:

| Case | Gold | Prediction | Action |
|------|------|------------|--------|
| True Negative | NA | NA | Skip (correct) |
| False Positive | NA | Relation | Increment guessed count |
| False Negative | Relation | NA | Increment gold count |
| Classification | Relation | Relation | Update all counters, check correctness |

Sources: [code/score.py:20-96]()

## Output Files and Results

The evaluation system generates comprehensive output files for analysis:

### TACRED Output Files

| File Pattern | Content | Purpose |
|--------------|---------|---------|
| `eval_results_*.txt` | Dev set metrics | Performance on development set |
| `test_results_*.txt` | Test set metrics | Performance on test set |
| `eval_pred_*.txt` | Dev predictions | Predicted relation labels |
| `eval_gold_*.txt` | Dev gold labels | True relation labels |
| `test_pred_*.txt` | Test predictions | Test set predictions |
| `test_gold_*.txt` | Test gold labels | Test set true labels |

### FewRel Output Files

| File Pattern | Content | Metrics Included |
|--------------|---------|------------------|
| `eval_results_*.txt` | Dev set results | Loss, accuracy |
| `test_results_*.txt` | Test set results | Loss, accuracy |
| `eval_pred_*.txt` | Dev predictions | Numeric relation IDs |
| `eval_gold_*.txt` | Dev gold labels | Numeric relation IDs |

Sources: [code/eval_tacred.py:508-594](), [code/eval_fewrel.py:480-531]()

## Usage Examples

### Running TACRED Evaluation

```bash
python eval_tacred.py \
    --data_dir /path/to/tacred \
    --ernie_model /path/to/ernie \
    --output_dir /path/to/checkpoints \
    --max_seq_length 128 \
    --eval_batch_size 8 \
    --threshold 0.3
```

### Running FewRel Evaluation

```bash
python eval_fewrel.py \
    --data_dir /path/to/fewrel \
    --ernie_model /path/to/ernie \
    --output_dir /path/to/checkpoints \
    --max_seq_length 128 \
    --eval_batch_size 8
```

### Using Standalone Scorer

```bash
python score.py gold_labels.txt predictions.txt
```

Sources: [code/eval_tacred.py:339-599](), [code/eval_fewrel.py:298-535](), [code/score.py:98-111]()

---

# Page: Entity Typing Evaluation

# Entity Typing Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/eval_figer.py](code/eval_figer.py)
- [code/eval_typing.py](code/eval_typing.py)

</details>



This document covers the evaluation framework for entity typing tasks in ERNIE, including metrics calculation, data processing, and model evaluation pipelines. The system supports both general entity typing datasets and specific evaluation protocols like FIGER.

For information about entity typing fine-tuning procedures, see [Entity Typing](#4.3). For relation classification evaluation, see [Relation Classification Evaluation](#5.1).

## System Overview

The entity typing evaluation system provides a comprehensive framework for evaluating fine-tuned ERNIE models on entity classification tasks. It handles multi-label classification scenarios where entities can belong to multiple semantic types simultaneously.

```mermaid
graph TB
    subgraph "Data Processing"
        A["JSON Files<br/>(train.json, dev.json, test.json)"] --> B["TypingProcessor"]
        B --> C["InputExample Objects"]
        C --> D["convert_examples_to_features()"]
        D --> E["InputFeatures with Entity Info"]
    end
    
    subgraph "Entity Integration"
        F["kg_embed/entity2id.txt"] --> G["entity2id mapping"]
        H["kg_embed/entity2vec.vec"] --> I["Entity Embeddings"]
        G --> D
        I --> J["PyTorch Embedding Layer"]
    end
    
    subgraph "Model Evaluation"
        E --> K["TensorDataset"]
        J --> L["BertForEntityTyping Model"]
        K --> M["DataLoader"]
        M --> L
        L --> N["Logits Output"]
    end
    
    subgraph "Metrics Calculation"
        N --> O["accuracy() function"]
        O --> P["loose_macro() / loose_micro()"]
        P --> Q["F1, Precision, Recall"]
        Q --> R["Results Files"]
    end
    
    style A fill:#e1f5fe
    style R fill:#e8f5e8
    style L fill:#fff3e0
```

**Entity Typing Evaluation Pipeline**

Sources: [code/eval_typing.py:1-576](), [code/eval_figer.py:1-582]()

## Core Data Structures

The evaluation system uses several key classes to represent and process entity typing data:

| Class | Purpose | Key Attributes |
|-------|---------|----------------|
| `InputExample` | Single training/test example | `guid`, `text_a`, `text_b`, `label` |
| `InputFeatures` | Processed model input | `input_ids`, `input_mask`, `segment_ids`, `input_ent`, `ent_mask`, `labels` |
| `TypingProcessor` | Data processing interface | Methods for loading train/dev/test data |

### InputExample Structure

```mermaid
graph LR
    A["InputExample"] --> B["guid: int<br/>Unique identifier"]
    A --> C["text_a: tuple<br/>(sentence, span_info)"]
    A --> D["text_b: list<br/>Entity candidates"]
    A --> E["label: list<br/>Entity type labels"]
    
    C --> F["Sentence text"]
    C --> G["Entity span positions"]
    D --> H["Candidate entities<br/>with confidence scores"]
```

**InputExample Data Structure**

Sources: [code/eval_typing.py:47-66](), [code/eval_figer.py:47-66]()

### Feature Conversion Process

The `convert_examples_to_features()` function transforms raw examples into model-ready tensors:

```mermaid
graph TD
    A["Raw Example"] --> B["Text Processing"]
    B --> C["Add Entity Markers<br/>\"。 entity 。\""]
    C --> D["Tokenization"]
    D --> E["BertTokenizer_label.tokenize()"]
    D --> F["BertTokenizer.tokenize()"]
    
    E --> G["Target Entity Tokens"]
    F --> H["Context Entity Tokens"]
    
    G --> I["Entity Span Identification"]
    H --> I
    I --> J["Entity ID Lookup<br/>entity2id.txt"]
    J --> K["Feature Tensors"]
    
    K --> L["input_ids"]
    K --> M["input_mask"] 
    K --> N["segment_ids"]
    K --> O["input_ent"]
    K --> P["ent_mask"]
    K --> Q["labels"]
```

**Feature Conversion Pipeline**

Sources: [code/eval_typing.py:155-272](), [code/eval_figer.py:155-272]()

## Evaluation Pipeline

The main evaluation process iterates through saved model checkpoints and evaluates each on development and test sets:

### Model Loading and Setup

```mermaid
graph TB
    A["Output Directory"] --> B["List Model Files<br/>pytorch_model.bin_*"]
    B --> C["For each model file"]
    
    C --> D["Load Model State"]
    D --> E["BertForEntityTyping.from_pretrained()"]
    E --> F["Load Entity Embeddings<br/>kg_embed/entity2vec.vec"]
    
    F --> G["Dev Set Evaluation<br/>mark=True"]
    F --> H["Test Set Evaluation<br/>mark=False"]
    
    G --> I["eval_results_*.txt"]
    H --> J["test_results_*.txt"]
```

**Model Evaluation Loop**

Sources: [code/eval_typing.py:454-572](), [code/eval_figer.py:454-578]()

### Inference Process

The model inference handles both text and entity information:

```python
# Entity embedding lookup
input_ent = embed(input_ent+1)

# Forward pass with entity information
tmp_eval_loss = model(input_ids, segment_ids, input_mask, input_ent, ent_mask, labels)
logits = model(input_ids, segment_ids, input_mask, input_ent, ent_mask)
```

Sources: [code/eval_typing.py:498-508](), [code/eval_figer.py:498-508]()

## Metrics Calculation

The evaluation system computes multiple metrics for multi-label classification:

### Accuracy Function

The `accuracy()` function converts logits to predictions and compares with ground truth:

| Evaluation Script | Prediction Logic |
|-------------------|------------------|
| `eval_typing.py` | `x1[i] > 0` |
| `eval_figer.py` | `x1[i] > 0 or x1[i] == top` |

The FIGER evaluation includes the highest scoring label even if it's negative, representing a stricter evaluation protocol.

Sources: [code/eval_typing.py:293-309](), [code/eval_figer.py:293-309]()

### Macro and Micro Metrics

```mermaid
graph TD
    A["Predictions and Labels"] --> B["loose_macro()"]
    A --> C["loose_micro()"]
    
    B --> D["Per-entity Precision/Recall"]
    D --> E["Average across entities"]
    E --> F["Macro F1"]
    
    C --> G["Global TP/FP/FN counts"]
    G --> H["Overall Precision/Recall"]
    H --> I["Micro F1"]
    
    F --> J["Final Metrics"]
    I --> J
```

**Metrics Calculation Flow**

### Loose Evaluation Metrics

The system implements "loose" evaluation where partial matches are counted:

- **Loose Macro**: Averages precision/recall per entity, then computes F1
- **Loose Micro**: Computes global precision/recall across all predictions, then F1

```python
def loose_macro(true, pred):
    for true_labels, predicted_labels in zip(true, pred):
        if len(predicted_labels) > 0:
            p += len(set(predicted_labels).intersection(set(true_labels))) / float(len(predicted_labels))
        if len(true_labels):
            r += len(set(predicted_labels).intersection(set(true_labels))) / float(len(true_labels))
```

Sources: [code/eval_typing.py:529-540](), [code/eval_figer.py:529-540]()

## Dataset Integration

### Data Format

The evaluation system expects JSON files with the following structure:

```json
{
  "sent": "sentence text",
  "start": 10,
  "end": 15,
  "ents": [["entity_id", start_pos, end_pos, confidence]],
  "labels": ["type1", "type2"]
}
```

### Entity Processing

```mermaid
graph LR
    A["Raw Sentence"] --> B["Entity Span Marking"]
    B --> C["\"。 entity 。\"<br/>Special markers"]
    C --> D["Position Adjustment"]
    D --> E["Tokenization"]
    E --> F["Entity Filtering<br/>threshold > 0.3"]
    F --> G["ID Mapping"]
    G --> H["Feature Tensors"]
```

**Entity Processing Flow**

The system adds special markers around target entities and adjusts positions of other entities accordingly.

Sources: [code/eval_typing.py:168-182](), [code/eval_figer.py:168-182]()

## Configuration Parameters

Key evaluation parameters:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `max_seq_length` | 128 | Maximum input sequence length |
| `eval_batch_size` | 8 | Batch size for evaluation |
| `threshold` | 0.3 | Entity confidence threshold |
| `do_lower_case` | False | Whether to lowercase input text |

## Output Format

Evaluation results are saved in text files with the following metrics:

- `eval_loss`: Average evaluation loss
- `eval_accuracy`: Exact match accuracy
- `macro`: (precision, recall, f1) for macro averaging
- `micro`: (precision, recall, f1) for micro averaging

Sources: [code/eval_typing.py:557-571](), [code/eval_figer.py:563-577]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/data_utils.py](code/data_utils.py)
- [code/indexed_dataset.py](code/indexed_dataset.py)

</details>



This document provides reference documentation for utilities, data formats, and advanced configuration options in the ERNIE codebase. It covers the low-level components that support data processing, model training, and evaluation workflows.

For information about core model implementations, see [Core Components](#2). For data preparation workflows, see [Data Preparation Pipeline](#3). For training procedures, see [Training and Fine-tuning](#4).

## Data Processing Utilities

The ERNIE system includes several utility functions for efficient data processing, batching, and manipulation during training and evaluation.

### Core Data Functions

The `data_utils.py` module provides fundamental utilities for handling sequence data and batch processing:

```mermaid
graph TD
    subgraph "Input Processing"
        A[Raw_Sequences] --> B["collate_tokens()"]
        C[Language_Pairs] --> D["infer_language_pair()"]
    end
    
    subgraph "Batch Management" 
        E[Dataset_Indices] --> F["filter_by_size()"]
        F --> G["batch_by_size()"]
        G --> H[Optimized_Batches]
    end
    
    subgraph "Utility Functions"
        I[Filtered_Elements] --> J["collect_filtered()"]
        K[Random_Operations] --> L["numpy_seed()"]
    end
    
    B --> H
    D --> H
    J --> F
    L --> G
```

**Sequence Collation and Padding**

The `collate_tokens` function handles the conversion of variable-length sequences into padded tensors suitable for batch processing. It supports both left and right padding configurations and can optionally move end-of-sequence tokens to the beginning for specific model architectures.

**Batch Size Optimization**

The `batch_by_size` function implements dynamic batching that maximizes GPU utilization by grouping sequences of similar lengths while respecting memory constraints defined by `max_tokens` and `max_sentences` parameters.

**Size-based Filtering**

The `filter_by_size` function removes sequences that exceed specified length limits, with support for both scalar and component-wise size constraints. This prevents out-of-memory errors during training on variable-length data.

Sources: [code/data_utils.py:24-40](), [code/data_utils.py:75-117](), [code/data_utils.py:119-173]()

### Advanced Filtering and Collection

```mermaid
graph LR
    subgraph "Filter Pipeline"
        A[Input_Iterable] --> B["collect_filtered()"]
        B --> C[Valid_Elements]
        B --> D[Filtered_Elements]
    end
    
    subgraph "Size Constraints"
        E[Max_Positions] --> F["filter_by_size()"]
        G[Size_Function] --> F
        F --> H[Valid_Indices]
        F --> I[Skipped_Indices]
    end
    
    C --> F
    
    subgraph "Error Handling"
        I --> J["raise_exception=True"]
        J --> K[Exception_Raised]
        I --> L["raise_exception=False"] 
        L --> M[Warning_Logged]
    end
```

The filtering system supports flexible size constraints including dictionary-based multi-dimensional limits and handles invalid samples gracefully with configurable error behavior.

Sources: [code/data_utils.py:58-73](), [code/data_utils.py:87-117]()

## Indexed Dataset System

The ERNIE system uses an indexed dataset format for efficient random access to large training datasets. This system provides memory-mapped access to binary data files with associated index structures.

### Dataset Architecture

```mermaid
graph TB
    subgraph "File Structure"
        A[prefix.idx] --> B["IndexedDataset"]
        C[prefix.bin] --> B
    end
    
    subgraph "IndexedDataset Class"
        B --> D[read_index]
        B --> E[read_data] 
        B --> F[__getitem__]
        B --> G[__len__]
    end
    
    subgraph "Cached Variant"
        H["IndexedCachedDataset"] --> I[prefetch]
        H --> J[cache_index]
        H --> K[supports_prefetch]
    end
    
    subgraph "Builder Class"
        L["IndexedDatasetBuilder"] --> M[add_item]
        L --> N[merge_file_]
        L --> O[finalize]
    end
    
    B --> H
    M --> A
    N --> C
```

**Core Dataset Classes**

- `IndexedDataset`: Base class providing memory-mapped access to binary tensor data with index lookup
- `IndexedCachedDataset`: Enhanced version with prefetching capabilities for improved performance
- `IndexedDatasetBuilder`: Utility class for creating new indexed datasets from tensor sequences

**File Format Specification**

The indexed dataset format consists of two files:
- `.idx` file: Contains metadata, data type information, size arrays, and offset tables
- `.bin` file: Contains the actual tensor data in binary format

Sources: [code/indexed_dataset.py:51-107](), [code/indexed_dataset.py:109-148](), [code/indexed_dataset.py:149-207]()

### Data Type Support and Storage

```mermaid
graph LR
    subgraph "Supported Types"
        A["np.uint8 (code=1)"] --> B[Element_Size_1]
        C["np.int8 (code=2)"] --> B
        D["np.int16 (code=3)"] --> E[Element_Size_2]
        F["np.int32 (code=4)"] --> G[Element_Size_4]
        H["np.int64 (code=5)"] --> I[Element_Size_8]
        J["np.float (code=6)"] --> G
        K["np.double (code=7)"] --> I
    end
    
    subgraph "Storage Layout"
        L[Magic_Header] --> M[Version_Info]
        M --> N[Type_Code]
        N --> O[Element_Size]
        O --> P[Dimension_Offsets]
        P --> Q[Data_Offsets] 
        Q --> R[Size_Arrays]
    end
    
    B --> N
    E --> N
    G --> N
    I --> N
```

The system supports multiple numeric data types with efficient binary storage and automatic endianness handling. The index structure enables O(1) random access to individual tensor samples.

Sources: [code/indexed_dataset.py:26-41](), [code/indexed_dataset.py:62-74](), [code/indexed_dataset.py:150-158]()

## Data Iterator and Batching Integration

The data utilities integrate with PyTorch's DataLoader system to provide efficient batching for the ERNIE training pipeline:

```mermaid
graph TD
    subgraph "Dataset Integration"
        A["IndexedDataset"] --> B["torch.utils.data.Dataset"]
        C["data_utils functions"] --> D["DataLoader"]
    end
    
    subgraph "Batching Pipeline"
        E[Dataset_Indices] --> F["filter_by_size()"]
        F --> G["batch_by_size()"]
        G --> H[Batch_Indices]
        H --> I["collate_tokens()"]
        I --> J[Padded_Tensors]
    end
    
    subgraph "Memory Management"
        K["IndexedCachedDataset"] --> L[prefetch]
        L --> M[Cache_Optimization]
        N[Max_Tokens] --> G
        O[Max_Sentences] --> G
    end
    
    B --> E
    D --> F
    M --> I
```

This integration enables efficient processing of large-scale pre-training data while maintaining memory efficiency through cached access patterns and dynamic batching strategies.

Sources: [code/indexed_dataset.py:51-52](), [code/indexed_dataset.py:116-137](), [code/data_utils.py:119-173]()

## Configuration and Advanced Options

### Batch Size Optimization Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `max_tokens` | int | Maximum tokens per batch | None (unlimited) |
| `max_sentences` | int | Maximum sequences per batch | None (unlimited) |
| `required_batch_size_multiple` | int | Batch size must be multiple of this value | 1 |

### Size Filtering Options

| Parameter | Type | Description |
|-----------|------|-------------|
| `max_positions` | int/float/dict/tuple | Maximum allowed sequence lengths |
| `raise_exception` | bool | Whether to raise exception on filtered samples |

### Dataset Builder Configuration

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `dtype` | numpy.dtype | Data type for stored tensors | `np.int32` |
| `fix_lua_indexing` | bool | Adjust for 1-based Lua indexing | False |

Sources: [code/data_utils.py:119-141](), [code/data_utils.py:75-86](), [code/indexed_dataset.py:160-166]()

## Error Handling and Diagnostics

The reference utilities include comprehensive error handling and diagnostic capabilities:

```mermaid
graph TD
    subgraph "Size Validation"
        A[Input_Sample] --> B["check_size()"]
        B --> C{Valid_Size?}
        C -->|Yes| D[Include_Sample]
        C -->|No| E[Add_to_Ignored]
    end
    
    subgraph "Error Modes"
        E --> F{raise_exception?}
        F -->|True| G[Raise_Exception]
        F -->|False| H[Log_Warning]
    end
    
    subgraph "Dataset Validation"
        I[Index_Access] --> J["check_index()"]
        J --> K{Valid_Index?}
        K -->|Yes| L[Return_Data]
        K -->|No| M[IndexError]
    end
```

The system provides detailed warnings about filtered samples and maintains diagnostic information to help optimize batch configurations and identify data quality issues.

Sources: [code/data_utils.py:101-117](), [code/indexed_dataset.py:78-81]()

---

# Page: Data Utilities and Formats

# Data Utilities and Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/data_utils.py](code/data_utils.py)
- [code/indexed_dataset.py](code/indexed_dataset.py)
- [code/iterators.py](code/iterators.py)
- [pretrain_data/sample.bin](pretrain_data/sample.bin)
- [pretrain_data/sample.idx](pretrain_data/sample.idx)

</details>



This document covers the low-level data utilities and file formats used throughout the ERNIE system for efficient data loading, iteration, and processing. These utilities provide the foundation for handling large-scale pre-training datasets and managing data flow during both training and evaluation.

For information about the high-level data preparation pipeline (Wikipedia processing, entity extraction), see [Data Preparation Pipeline](#3). For training procedures that use these utilities, see [Training and Fine-tuning](#4).

## Binary Dataset Format

The ERNIE system uses a custom binary format based on the TorchNet IndexedDataset specification for efficient storage and random access of large datasets.

### IndexedDataset Structure

```mermaid
graph TB
    subgraph "Binary Files"
        A["prefix.idx<br/>Index File"] --> B["TNTIDX Header<br/>Magic + Version"]
        B --> C["Metadata<br/>dtype, element_size, size"]
        C --> D["Offset Arrays<br/>dim_offsets, data_offsets"]
        D --> E["Size Arrays<br/>tensor dimensions"]
        
        F["prefix.bin<br/>Data File"] --> G["Raw Binary Data<br/>Serialized tensors"]
    end
    
    subgraph "IndexedDataset Class"
        H["IndexedDataset"] --> I["read_index()"]
        H --> J["read_data()"]
        H --> K["__getitem__()"]
        
        I --> A
        J --> F
        K --> L["np.empty()"]
        K --> M["data_file.seek()"]
        K --> N["data_file.readinto()"]
    end
    
    subgraph "Builder Class"
        O["IndexedDatasetBuilder"] --> P["add_item()"]
        O --> Q["merge_file_()"]
        O --> R["finalize()"]
        
        P --> F
        R --> A
    end
```

The `IndexedDataset` class provides memory-mapped access to large binary datasets without loading everything into memory. Each dataset consists of two files:

- **Index file** (`.idx`): Contains metadata and offset information for random access
- **Data file** (`.bin`): Contains the actual serialized tensor data

Sources: [code/indexed_dataset.py:51-107](), [code/indexed_dataset.py:149-207]()

### Dataset Variants

```mermaid
graph LR
    A["IndexedDataset<br/>Basic memory-mapped access"] --> B["supports random access<br/>minimal memory usage"]
    
    C["IndexedCachedDataset<br/>Prefetch optimization"] --> D["supports_prefetch = True<br/>cache management"]
    C --> E["prefetch(indices)<br/>batch loading"]
    
    F["IndexedDatasetBuilder<br/>Creation and merging"] --> G["add_item(tensor)<br/>incremental building"]
    F --> H["merge_file_(path)<br/>combine datasets"]
    F --> I["finalize(index_file)<br/>write metadata"]
```

The system provides three main classes for working with indexed datasets:

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `IndexedDataset` | Basic random access to binary data | `__getitem__`, `check_index`, `read_index` |
| `IndexedCachedDataset` | Optimized batch prefetching | `prefetch`, `supports_prefetch` |
| `IndexedDatasetBuilder` | Dataset creation and merging | `add_item`, `merge_file_`, `finalize` |

Sources: [code/indexed_dataset.py:51-107](), [code/indexed_dataset.py:109-147](), [code/indexed_dataset.py:149-207]()

## Data Iteration Framework

### Iterator Hierarchy

```mermaid
graph TB
    subgraph "Core Iterators"
        A["CountingIterator<br/>count tracking"] --> B["__iter__()<br/>__next__()"]
        A --> C["skip(num_to_skip)<br/>has_next()"]
        
        D["GroupedIterator<br/>chunking"] --> E["chunk_size<br/>__next__()"]
        
        F["ShardedIterator<br/>distributed processing"] --> G["num_shards<br/>shard_id"]
        F --> H["itertools.islice()<br/>fill_value"]
    end
    
    subgraph "Batch Management"
        I["EpochBatchIterator<br/>multi-epoch training"] --> J["next_epoch_itr()<br/>shuffle control"]
        I --> K["state_dict()<br/>load_state_dict()"]
        I --> L["frozen_batches<br/>batch_sampler"]
        
        J --> M["_get_iterator_for_epoch()"]
        M --> N["shuffle_batches()"]
        M --> O["dataset.prefetch()"]
    end
    
    A --> I
    F --> I
```

The iteration framework provides several specialized iterator classes that work together to manage data flow during training:

**CountingIterator**: Wraps any iterable and maintains a count of consumed elements, enabling checkpoint/resume functionality.

**EpochBatchIterator**: The main iterator for multi-epoch training that supports:
- Deterministic shuffling between epochs
- Serializable state for checkpointing  
- Distributed training via sharding
- Dataset prefetching optimization

Sources: [code/iterators.py:17-51](), [code/iterators.py:53-181](), [code/iterators.py:183-211](), [code/iterators.py:213-246]()

### Data Flow Through Iterators

```mermaid
graph LR
    subgraph "Input"
        A["Dataset<br/>IndexedDataset"] --> B["batch_sampler<br/>List[List[int]]"]
    end
    
    subgraph "Processing Pipeline"
        B --> C["ShardedIterator<br/>distribute across GPUs"]
        C --> D["shuffle_batches()<br/>epoch randomization"]
        D --> E["dataset.prefetch()<br/>cache optimization"]
        E --> F["torch.utils.data.DataLoader<br/>collate_fn application"]
        F --> G["CountingIterator<br/>progress tracking"]
    end
    
    subgraph "Output"
        G --> H["Training Batches<br/>collated tensors"]
    end
    
    subgraph "State Management"
        I["state_dict()<br/>epoch + iterations_in_epoch"] --> J["load_state_dict()<br/>resume from checkpoint"]
    end
    
    G --> I
    J --> C
```

Sources: [code/iterators.py:77-181]()

## Data Processing Utilities

### Batch Formation and Filtering

```mermaid
graph TB
    subgraph "Size-based Filtering"
        A["filter_by_size()"] --> B["size_fn(idx)<br/>get sample size"]
        B --> C["max_positions<br/>size constraints"]
        C --> D["collect_filtered()<br/>separate valid/invalid"]
        D --> E["yield valid indices<br/>log filtered samples"]
    end
    
    subgraph "Dynamic Batching"
        F["batch_by_size()"] --> G["num_tokens_fn(idx)<br/>count tokens"]
        G --> H["max_tokens<br/>max_sentences"]
        H --> I["required_batch_size_multiple<br/>GPU alignment"]
        I --> J["is_batch_full()<br/>batch completion check"]
        J --> K["yield batch<br/>indices list"]
    end
    
    subgraph "Tensor Operations"
        L["collate_tokens()"] --> M["pad_idx, eos_idx<br/>special tokens"]
        M --> N["left_pad<br/>move_eos_to_beginning"]
        N --> O["padded 2d tensor<br/>batch x max_len"]
    end
```

The data utilities provide three main categories of processing functions:

**Size-based filtering** (`filter_by_size`): Removes samples that exceed size constraints, with support for:
- Single numeric limits
- Dictionary-based multi-dimensional constraints  
- Component-wise tuple comparisons

**Dynamic batching** (`batch_by_size`): Creates variable-size batches based on token counts while respecting:
- Maximum token limits per batch
- Maximum sentences per batch  
- Batch size alignment requirements for distributed training

**Token collation** (`collate_tokens`): Converts lists of variable-length tensors into padded rectangular batches with configurable padding strategies.

Sources: [code/data_utils.py:75-117](), [code/data_utils.py:119-173](), [code/data_utils.py:24-41]()

### Utility Functions

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `numpy_seed(seed)` | Context manager for reproducible randomization | `seed`: Random seed value |
| `infer_language_pair(path)` | Extract language codes from filenames | `path`: Directory containing dataset files |
| `collect_filtered(function, iterable, filtered)` | Filter with collection of rejected items | `function`: Filter predicate |

Sources: [code/data_utils.py:43-56](), [code/data_utils.py:14-22](), [code/data_utils.py:58-73]()

## File Format Specifications

### IndexedDataset Binary Format

The `.idx` and `.bin` file pair follows this structure:

**Index File Format (.idx)**:
```
Offset  | Size | Type   | Description
--------|------|--------|-------------
0       | 8    | char   | Magic: "TNTIDX\x00\x00"
8       | 8    | uint64 | Version: 1
16      | 8    | uint64 | Data type code
24      | 8    | uint64 | Element size in bytes
32      | 8    | uint64 | Number of samples
40      | 8    | uint64 | Total number of dimensions
48      | 8*(n+1) | int64 | Dimension offsets array
X       | 8*(n+1) | int64 | Data offsets array  
Y       | 8*d  | int64 | Size array (all dimensions)
```

**Data File Format (.bin)**:
- Raw binary data stored sequentially
- Each sample's tensor data serialized according to dtype
- Offsets in index file point to byte positions
- Support for multiple data types via `dtypes` mapping

Sources: [code/indexed_dataset.py:62-74](), [code/indexed_dataset.py:26-34](), [code/indexed_dataset.py:196-206]()

### Pre-training Data Samples

The repository includes sample pre-training data files demonstrating the binary format:

- `pretrain_data/sample.idx`: Index file with 78 samples 
- `pretrain_data/sample.bin`: Corresponding binary data file

These files contain preprocessed training instances ready for the ERNIE pre-training procedure, with entity and token information encoded in the indexed dataset format.

Sources: [pretrain_data/sample.idx:1-12](), [pretrain_data/sample.bin:1-20]()

---

# Page: Configuration and Deployment

# Configuration and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/knowledge_bert/__main__.py](code/knowledge_bert/__main__.py)
- [code/knowledge_bert/convert_tf_checkpoint_to_pytorch.py](code/knowledge_bert/convert_tf_checkpoint_to_pytorch.py)
- [code/knowledge_bert/file_utils.py](code/knowledge_bert/file_utils.py)

</details>



This page covers advanced configuration options, model conversion utilities, and deployment considerations for the ERNIE system. It focuses on the infrastructure components that support model management, file caching, and format conversion between different deep learning frameworks.

For information about basic setup and data preparation, see [Getting Started](#1.1). For details about training configuration, see [Training and Fine-tuning](#4).

## Model Conversion Utilities

The ERNIE codebase provides utilities for converting pre-trained models between TensorFlow and PyTorch formats, enabling interoperability with models trained in different frameworks.

### TensorFlow to PyTorch Conversion

The primary conversion utility handles the transformation of TensorFlow checkpoint files to PyTorch state dictionaries, preserving model weights and architecture specifications.

#### Conversion Process Flow

```mermaid
graph TD
    A["TensorFlow Checkpoint"] --> B["tf.train.list_variables()"]
    B --> C["tf.train.load_variable()"]
    C --> D["Weight Array Extraction"]
    
    E["BERT Config JSON"] --> F["BertConfig.from_json_file()"]
    F --> G["BertForPreTraining()"]
    
    D --> H["convert_tf_checkpoint_to_pytorch()"]
    G --> H
    
    H --> I["Weight Name Mapping"]
    I --> J["Shape Validation"]
    J --> K["torch.from_numpy()"]
    K --> L["PyTorch State Dict"]
    L --> M["torch.save()"]
    M --> N["PyTorch Model File"]
    
    subgraph "Parameter Mapping"
        O["kernel -> weight"]
        P["gamma -> weight"]
        Q["output_bias -> bias"]
        R["beta -> bias"]
    end
    
    I --> O
    I --> P
    I --> Q
    I --> R
```

Sources: [code/knowledge_bert/convert_tf_checkpoint_to_pytorch.py:30-87]()

#### Command Line Interface

The conversion utility can be accessed through the module's command-line interface, which validates arguments and invokes the conversion function.

```mermaid
graph LR
    A["python -m knowledge_bert"] --> B["__main__.main()"]
    B --> C["sys.argv validation"]
    C --> D["convert_tf_checkpoint_to_pytorch()"]
    
    E["TF_CHECKPOINT"] --> D
    F["TF_CONFIG"] --> D
    G["PYTORCH_DUMP_OUTPUT"] --> D
    
    D --> H["Converted PyTorch Model"]
```

The conversion process handles several critical transformations:

| TensorFlow Parameter | PyTorch Equivalent | Transformation |
|---------------------|-------------------|----------------|
| `kernel` | `weight` | Matrix transpose for linear layers |
| `gamma` | `weight` | Direct mapping |
| `output_bias` | `bias` | Direct mapping |
| `beta` | `bias` | Direct mapping |
| `*_embeddings` | `weight` | Embedding layer mapping |

Sources: [code/knowledge_bert/__main__.py:2-22](), [code/knowledge_bert/convert_tf_checkpoint_to_pytorch.py:49-84]()

## File Management and Caching System

The ERNIE system includes a comprehensive file management system that handles model downloading, caching, and local storage with automatic validation and metadata tracking.

### Caching Architecture

```mermaid
graph TD
    A["URL or Local Path"] --> B["cached_path()"]
    B --> C{"URL or Local?"}
    
    C -->|URL| D["get_from_cache()"]
    C -->|Local| E["File Exists Check"]
    
    D --> F["Cache Directory"]
    F --> G["PYTORCH_PRETRAINED_BERT_CACHE"]
    
    D --> H{"Cached?"}
    H -->|No| I["Download Process"]
    H -->|Yes| J["Return Cache Path"]
    
    I --> K["url_to_filename()"]
    K --> L["SHA256 Hash"]
    L --> M["HTTP/S3 Download"]
    
    subgraph "Download Handlers"
        N["http_get()"]
        O["s3_get()"]
    end
    
    M --> N
    M --> O
    
    N --> P["Temporary File"]
    O --> P
    P --> Q["Copy to Cache"]
    Q --> R["Create Metadata JSON"]
    R --> J
    
    E -->|Exists| S["Return Local Path"]
    E -->|Missing| T["FileNotFoundError"]
```

### Cache Management Functions

The file utilities provide several key functions for managing cached resources:

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `cached_path()` | Resolve URL or path to local file | `str` |
| `get_from_cache()` | Download and cache remote files | `str` |
| `url_to_filename()` | Generate deterministic cache filenames | `str` |
| `filename_to_url()` | Retrieve original URL from cached file | `Tuple[str, str]` |

The caching system supports multiple protocols and includes automatic ETag validation for cache freshness:

```mermaid
graph LR
    A["Remote Resource"] --> B{"Protocol"}
    B -->|HTTP/HTTPS| C["requests.head()"]
    B -->|S3| D["s3_etag()"]
    
    C --> E["ETag Header"]
    D --> F["S3 Object ETag"]
    
    E --> G["url_to_filename()"]
    F --> G
    
    G --> H["SHA256 Hash"]
    H --> I["Cache Filename"]
```

Sources: [code/knowledge_bert/file_utils.py:74-101](), [code/knowledge_bert/file_utils.py:165-221]()

## Configuration Management

### Environment Variables

The system recognizes several environment variables for configuration:

| Variable | Default Value | Purpose |
|----------|---------------|---------|
| `PYTORCH_PRETRAINED_BERT_CACHE` | `~/.pytorch_pretrained_bert` | Default cache directory |

### Cache Directory Structure

```mermaid
graph TD
    A["PYTORCH_PRETRAINED_BERT_CACHE"] --> B["Hashed Filenames"]
    B --> C["Model Files"]
    B --> D["Metadata JSON"]
    
    C --> E["SHA256.bin"]
    D --> F["SHA256.bin.json"]
    
    F --> G["{'url': '...', 'etag': '...'}"]
    
    subgraph "Metadata Format"
        H["Original URL"]
        I["ETag for Validation"]
        J["Download Timestamp"]
    end
```

The cache directory maintains both the downloaded files and associated metadata for tracking provenance and enabling cache validation.

Sources: [code/knowledge_bert/file_utils.py:26-27](), [code/knowledge_bert/file_utils.py:213-217]()

## Deployment Considerations

### Model Format Compatibility

The conversion utilities ensure compatibility across different deployment environments:

```mermaid
graph LR
    A["TensorFlow Training"] --> B["TF Checkpoint"]
    B --> C["convert_tf_checkpoint_to_pytorch()"]
    C --> D["PyTorch State Dict"]
    
    D --> E["Local Deployment"]
    D --> F["Cloud Deployment"]
    D --> G["Edge Deployment"]
    
    subgraph "Supported Formats"
        H["*.ckpt (TensorFlow)"]
        I["*.bin (PyTorch)"]
        J["*.json (Config)"]
    end
```

### File System Requirements

The caching system requires appropriate file system permissions and sufficient storage space:

- **Cache Directory**: Write permissions for model downloads
- **Temporary Space**: Sufficient space for concurrent downloads
- **Network Access**: HTTP/HTTPS and S3 connectivity for remote models

### Error Handling and Recovery

The file utilities include comprehensive error handling for common deployment scenarios:

```mermaid
graph TD
    A["File Operation"] --> B{"Error Type"}
    
    B -->|Network| C["requests.RequestException"]
    B -->|S3| D["ClientError"]
    B -->|File System| E["FileNotFoundError"]
    B -->|Validation| F["AssertionError"]
    
    C --> G["Retry Logic"]
    D --> H["@s3_request Wrapper"]
    E --> I["Path Validation"]
    F --> J["Shape Mismatch Report"]
    
    H --> K["404 -> FileNotFoundError"]
    J --> L["Expected vs Actual Shapes"]
```

Sources: [code/knowledge_bert/file_utils.py:117-133](), [code/knowledge_bert/file_utils.py:77-82](), [code/knowledge_bert/convert_tf_checkpoint_to_pytorch.py:77-82]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)

</details>



This document provides information for developers working on the ERNIE codebase, including project structure, dependencies, development environment setup, and contribution guidelines. This covers the technical aspects of setting up a development environment and understanding the codebase organization.

For information about configuring and deploying trained models, see [Configuration and Deployment](#6.2). For details about data preparation workflows, see [Data Preparation Pipeline](#3).

## Project Structure

The ERNIE repository is organized into several major components that work together to provide knowledge-enhanced language model capabilities. Understanding this structure is essential for effective development.

### Repository Organization

```mermaid
graph TD
    subgraph "Root Directory"
        A["ERNIE/"]
    end
    
    subgraph "Core Model Implementation"
        B["knowledge_bert/"]
        C["modeling.py"]
        D["tokenization.py"] 
        E["optimization.py"]
    end
    
    subgraph "Data Processing Scripts"
        F["pretrain_data/"]
        G["WikiExtractor.py"]
        H["extract.py"]
        I["create_ids.py"]
        J["create_instances.py"]
        K["merge.py"]
    end
    
    subgraph "Training Scripts"
        L["run_pretrain.py"]
        M["run_tacred.py"]
        N["run_fewrel.py"]
        O["run_typing.py"]
    end
    
    subgraph "Evaluation Scripts"
        P["eval_tacred.py"]
        Q["eval_fewrel.py"]
        R["eval_typing.py"]
        S["eval_figer.py"]
    end
    
    subgraph "Knowledge Graph Data"
        T["kg_embed/"]
        U["entity2id.txt"]
        V["entity2vec.vec"]
    end
    
    subgraph "Configuration"
        W["LICENSE"]
        X[".gitignore"]
    end
    
    A --> B
    A --> F
    A --> L
    A --> P
    A --> T
    A --> W
    
    B --> C
    B --> D
    B --> E
    
    F --> G
    F --> H
    F --> I
    F --> J
    F --> K
    
    T --> U
    T --> V
```

Sources: [.gitignore:1-122](), [LICENSE:1-22]()

### Key Directories and Files

| Directory/File | Purpose | Key Components |
|----------------|---------|----------------|
| `knowledge_bert/` | Core model implementation | `modeling.py`, `tokenization.py`, `optimization.py` |
| `pretrain_data/` | Data processing pipeline | Wikipedia extraction and preprocessing scripts |
| `kg_embed/` | Knowledge graph embeddings | Entity mappings and pre-trained embeddings |
| Root-level scripts | Training and evaluation | `run_*.py` and `eval_*.py` scripts |

## Development Environment Setup

### Dependencies

The ERNIE codebase is built on Python and requires several key dependencies for different components:

**Core Dependencies:**
- Python 3.6+
- PyTorch (for model implementation)
- Transformers library (BERT base implementation)
- NumPy, SciPy (numerical computations)

**Data Processing Dependencies:**
- MediaWiki API client (for entity linking)
- JSON processing libraries
- Text processing utilities

**Optional Dependencies:**
- TensorFlow (legacy support, as indicated by `tensorflow_code` in `.gitignore`)
- Jupyter Notebook (for development and analysis)
- Development tools (pytest, coverage, mypy)

Sources: [.gitignore:121-122]()

### Environment Configuration

The project uses standard Python development practices with virtual environment support:

```mermaid
graph LR
    subgraph "Development Environment"
        A["venv/"] --> B["Python Dependencies"]
        C[".env"] --> D["Environment Variables"]
        E["__pycache__/"] --> F["Compiled Python Files"]
    end
    
    subgraph "IDE Support"
        G[".vscode/"] --> H["VS Code Configuration"]
        I[".spyderproject"] --> J["Spyder IDE Settings"]
    end
    
    subgraph "Build Artifacts"
        K["build/"] --> L["Distribution Files"]
        M["dist/"] --> N["Package Distributions"]
        O["*.egg-info/"] --> P["Package Metadata"]
    end
```

The `.gitignore` file excludes common development artifacts including virtual environments, IDE configurations, and build outputs.

Sources: [.gitignore:91-99](), [.gitignore:118-119](), [.gitignore:11-28]()

## Code Architecture and Key Classes

Understanding the core classes and their relationships is crucial for development work on ERNIE.

### Core Model Classes

```mermaid
graph TD
    subgraph "knowledge_bert.modeling"
        A["BertModel"] --> B["BertForPreTraining"]
        A --> C["BertForSequenceClassification"] 
        A --> D["BertForEntityTyping"]
        A --> E["BertForQuestionAnswering"]
        
        F["BertEmbeddings"] --> A
        G["BertEncoder"] --> A
        H["BertPooler"] --> A
    end
    
    subgraph "knowledge_bert.tokenization"
        I["BertTokenizer"] --> J["Entity-aware tokenization"]
        J --> K["Token + Entity ID mapping"]
    end
    
    subgraph "knowledge_bert.optimization"
        L["BertAdam"] --> M["Knowledge-enhanced training"]
        N["WarmupLinearSchedule"] --> M
    end
    
    subgraph "Training Scripts Integration"
        O["run_pretrain.py"] --> B
        P["run_tacred.py"] --> C
        Q["run_typing.py"] --> D
    end
    
    I --> A
    L --> O
    L --> P
    L --> Q
```

### Data Processing Pipeline Classes

The data processing components work together to transform raw Wikipedia data into training-ready instances:

| Script | Primary Function | Key Classes/Functions |
|--------|------------------|----------------------|
| `WikiExtractor.py` | HTML cleaning | Text extraction utilities |
| `extract.py` | Entity extraction | Anchor link processing |
| `create_ids.py` | ID mapping | Token and entity ID creation |
| `create_instances.py` | Training instance creation | MLM, NSP, entity prediction |
| `merge.py` | Dataset merging | Training data consolidation |

Sources: Based on system architecture diagrams and component relationships

## Development Workflow

### Code Organization Principles

1. **Separation of Concerns**: Data processing, model implementation, and task-specific training are cleanly separated
2. **Modularity**: Core BERT functionality is extended rather than modified
3. **Reusability**: Common utilities are shared across training and evaluation scripts

### Testing and Quality Assurance

The project includes standard Python development tools for quality assurance:

**Testing Infrastructure:**
- Unit test support (`.pytest_cache/`, `coverage.xml` in `.gitignore`)
- Coverage reporting (`htmlcov/`, `.coverage.*`)
- Type checking support (`.mypy_cache/`)

**Code Quality Tools:**
- Static analysis configuration
- Automated testing pipelines
- Coverage measurement

Sources: [.gitignore:40-51](), [.gitignore:110-116]()

## Contribution Guidelines

### License and Legal

The project is licensed under the MIT License, allowing for broad usage and contribution while maintaining copyright attribution requirements.

**Key License Terms:**
- Free usage, modification, and distribution
- Copyright notice must be preserved
- No warranty provided

### Development Standards

**File Organization:**
- Follow existing directory structure
- Maintain separation between core model code and task-specific scripts
- Include appropriate documentation for new components

**Ignored Files:**
Development artifacts that should not be committed include:
- Compiled Python files (`*.pyc`, `__pycache__/`)
- Virtual environments (`venv/`, `env/`)
- IDE-specific files (`.vscode/`, `.spyderproject`)
- Build artifacts (`build/`, `dist/`)
- Jupyter notebook checkpoints (`.ipynb_checkpoints`)

### Integration Points

When contributing new functionality, consider integration with existing components:

1. **Model Extensions**: New task-specific models should extend the base `BertModel` class
2. **Data Processing**: New data sources should follow the established pipeline pattern
3. **Evaluation**: New tasks should include corresponding evaluation scripts
4. **Configuration**: New parameters should be properly documented and validated

Sources: [LICENSE:1-22](), [.gitignore:1-122]()