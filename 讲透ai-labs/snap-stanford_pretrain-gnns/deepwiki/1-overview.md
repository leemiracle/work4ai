<!-- source: DeepWiki mcp.deepwiki.com · repo snap-stanford/pretrain-gnns · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the pre-training strategies for Graph Neural Networks (GNNs) implemented in this repository. The system implements the methodologies described in the paper "Strategies for Pre-training Graph Neural Networks" (Hu et al., ICLR 2020), focusing on various self-supervised and supervised pre-training approaches for GNNs and their fine-tuning for downstream tasks in chemistry and biology domains.

For specific pre-training methodologies, see [Pre-training Strategies](#2). For the fine-tuning process, refer to [Fine-tuning Pipeline](#3).

Sources: [README.md:1-20]()

## System Overview

The repository implements a framework for pre-training Graph Neural Networks (GNNs) using multiple strategies, followed by fine-tuning these models on downstream tasks. The system supports applications in both chemistry and biology domains, with specialized components for each.

```mermaid
flowchart TD
    subgraph "Data Sources"
        chem["Chemistry Dataset"]
        bio["Biology Dataset"]
    end
    
    subgraph "Pre-training Phase"
        self["Self-supervised Pre-training"]
        sup["Supervised Pre-training"]
        
        self --> context["Context Prediction"]
        self --> masking["Masking"]
        self --> edge["Edge Prediction"]
        self --> dgi["Deep Graph InfoMax"]
        sup --> supervised["Supervised Learning"]
    end
    
    subgraph "GNN Models"
        gin["GIN"]
        gcn["GCN"]
        gat["GAT"]
        sage["GraphSAGE"]
    end
    
    subgraph "Fine-tuning Phase"
        ft["finetune.py"]
    end
    
    chem --> self
    bio --> self
    chem --> sup
    bio --> sup
    
    context --> gin & gcn & gat & sage
    masking --> gin & gcn & gat & sage
    edge --> gin & gcn & gat & sage
    dgi --> gin & gcn & gat & sage
    supervised --> gin & gcn & gat & sage
    
    gin & gcn & gat & sage --> ft
```

Sources: [README.md:41-69]()

## Pre-training Strategies

The system implements five different pre-training strategies:

1. **Context Prediction**: Predicts the surrounding graph structures of a node
2. **Masking**: Predicts masked node/edge features
3. **Edge Prediction**: Predicts the existence of edges between nodes
4. **Deep Graph InfoMax**: Maximizes mutual information between node representations and graph-level representations
5. **Supervised Pre-training**: Uses labeled data for pre-training before fine-tuning

These strategies are implemented in separate Python scripts for both chemistry and biology domains.

```mermaid
graph LR
    subgraph "Self-supervised Pre-training"
        cp["pretrain_contextpred.py"]
        ma["pretrain_masking.py"]
        ep["pretrain_edgepred.py"]
        dgi["pretrain_deepgraphinfomax.py"]
    end

    subgraph "Supervised Pre-training"
        sp["pretrain_supervised.py"]
    end

    subgraph "Fine-tuning"
        ft["finetune.py"]
    end

    cp & ma & ep & dgi --> model["Pre-trained Model"]
    sp --> model
    model --> ft
```

Sources: [README.md:44-57]()

## Pre-training and Fine-tuning Process

The overall workflow consists of two main phases: pre-training and fine-tuning.

```mermaid
flowchart TD
    subgraph "Pre-training Phase"
        raw["Raw Data"] --> preprocess["Data Processing"]
        preprocess --> pretrain["Pre-training Scripts"]
        pretrain --> save["Save Pre-trained Model"]
    end
    
    subgraph "Fine-tuning Phase"
        load["Load Pre-trained Model"] --> tune["Fine-tune on Downstream Task"]
        tune --> eval["Evaluate Performance"]
    end
    
    save --> load
```

The pre-training phase builds general graph representations, while the fine-tuning phase adapts these representations for specific downstream tasks.

Sources: [README.md:41-69]()

## Model Architecture

The system primarily focuses on Graph Isomorphism Network (GIN) models but also supports other GNN architectures including Graph Convolutional Networks (GCN), Graph Attention Networks (GAT), and GraphSAGE.

```mermaid
classDiagram
    class MessagePassing {
        +propagate()
        +message()
        +update()
    }
    
    class GNNLayer {
        <<interface>>
        +forward()
    }
    
    class GNN {
        +num_layer
        +emb_dim
        +forward()
    }
    
    class GNN_graphpred {
        +num_tasks
        +graph_pooling
        +from_pretrained()
        +forward()
    }
    
    MessagePassing <|-- GNNLayer
    GNNLayer <|-- GINConv
    GNNLayer <|-- GCNConv
    GNNLayer <|-- GATConv
    GNNLayer <|-- GraphSAGEConv
    
    GNN --* GNNLayer: contains
    GNN <|-- GNN_graphpred
```

The architecture follows a hierarchical design where all GNN models inherit from a common message passing framework, with specialized implementations for different types of graph convolutions.

Sources: [README.md:65-66]()

## Application Domains

The system is designed to work with two main application domains:

### Chemistry
- Molecular graph representation learning
- Pre-trained models available in `chem/model_gin/` and `chem/model_architecture/`
- Datasets provided for both pre-training and downstream tasks

### Biology
- Biological network representation learning
- Pre-trained models available in `bio/model_gin/` and `bio/model_architecture/`
- Specialized components for handling biological data

```mermaid
graph TD
    subgraph "Chemistry Domain"
        chem_data["Chemistry Dataset"]
        chem_pretrain["Pre-training"]
        chem_model["Pre-trained Models<br>chem/model_gin/<br>chem/model_architecture/"]
        chem_finetune["Fine-tuning"]
    end
    
    subgraph "Biology Domain"
        bio_data["Biology Dataset"]
        bio_pretrain["Pre-training"]
        bio_model["Pre-trained Models<br>bio/model_gin/<br>bio/model_architecture/"]
        bio_finetune["Fine-tuning"]
    end
    
    chem_data --> chem_pretrain
    chem_pretrain --> chem_model
    chem_model --> chem_finetune
    
    bio_data --> bio_pretrain
    bio_pretrain --> bio_model
    bio_model --> bio_finetune
```

Sources: [README.md:35-39](), [README.md:65-66]()

## Usage Flow

The typical usage flow involves downloading the appropriate dataset, running pre-training using one or more strategies, and then fine-tuning the model on a downstream task.

| Step | Command | Description |
|------|---------|-------------|
| 1. Dataset Download | - | Download and extract chemistry or biology datasets |
| 2. Self-supervised Pre-training | `python pretrain_*.py --output_model_file MODEL_PATH` | Choose one of the self-supervised strategies |
| 3. Supervised Pre-training (Optional) | `python pretrain_supervised.py --input_model_file INPUT_PATH --output_model_file OUTPUT_PATH` | Further pre-train with supervised learning |
| 4. Fine-tuning | `python finetune.py --model_file MODEL_PATH --dataset DATASET --filename OUTPUT_PATH` | Fine-tune on downstream tasks |

The repository also provides pre-trained models that can be used directly for fine-tuning without going through the pre-training steps.

Sources: [README.md:35-69]()

## System Requirements

The system has been tested on Python 3.7 with the following key dependencies:

- PyTorch 1.0.1
- PyTorch Geometric 1.0.3 (with related packages)
- RDKit 2019.03.1.0
- TensorBoardX 1.6

For reproducing results from the paper, the repository provides a script `finetune_tune.sh` that fine-tunes saved pre-trained models on each downstream dataset.

Sources: [README.md:21-33](), [README.md:68-69]()

---

