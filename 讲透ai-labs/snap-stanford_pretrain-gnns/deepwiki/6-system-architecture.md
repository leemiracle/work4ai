<!-- source: DeepWiki mcp.deepwiki.com · repo snap-stanford/pretrain-gnns · page 6 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bio/batch.py](bio/batch.py)
- [bio/dataloader.py](bio/dataloader.py)
- [bio/model.py](bio/model.py)

</details>



This document provides a technical overview of the system architecture for the Pre-train GNNs framework. It describes how various components interact with each other to enable effective pre-training and fine-tuning of Graph Neural Networks (GNNs). For specific information about pre-training strategies, see [Pre-training Strategies](#2), and for details on the fine-tuning process, see [Fine-tuning Pipeline](#3).

## 1. High-Level Architecture Overview

The Pre-train GNNs system consists of several interconnected components that work together to enable the pre-training and fine-tuning of GNNs for various tasks. The following diagram illustrates the high-level architecture:

```mermaid
flowchart TD
    subgraph "Data Layer"
        ChemData["Chemistry Dataset"]
        BioData["Biology Dataset"]
    end
    
    subgraph "Pre-training Layer"
        PretrainStrategies["Pre-training Strategies"]
        PretrainStrategies --> ContextPred["Context Prediction\n(pretrain_contextpred.py)"]
        PretrainStrategies --> Masking["Masking\n(pretrain_masking.py)"]
        PretrainStrategies --> EdgePred["Edge Prediction\n(pretrain_edgepred.py)"]
        PretrainStrategies --> DGI["Deep Graph InfoMax\n(pretrain_deepgraphinfomax.py)"]
        PretrainStrategies --> Supervised["Supervised Learning\n(pretrain_supervised.py)"]
    end
    
    subgraph "Model Layer"
        GNNModels["GNN Models"]
        GNNModels --> GIN["GIN\n(Graph Isomorphism Network)"]
        GNNModels --> GCN["GCN\n(Graph Convolutional Network)"]
        GNNModels --> GAT["GAT\n(Graph Attention Network)"]
        GNNModels --> GraphSAGE["GraphSAGE"]
    end
    
    subgraph "Fine-tuning Layer"
        FineTune["Fine-tuning\n(finetune.py)"]
        FineTuneTune["Experimental Pipeline\n(finetune_tune.sh)"]
    end
    
    ChemData --> PretrainStrategies
    BioData --> PretrainStrategies
    
    PretrainStrategies --> GNNModels
    GNNModels --> FineTune
    FineTuneTune --> FineTune
```

Sources: [README.md:1-70]()

The system follows a layered architecture where:
1. The **Data Layer** provides chemistry and biology datasets
2. The **Pre-training Layer** implements different pre-training strategies
3. The **Model Layer** contains various GNN implementations
4. The **Fine-tuning Layer** handles the fine-tuning of pre-trained models for downstream tasks

## 2. Data Flow Architecture

This diagram illustrates how data flows through the system during pre-training and fine-tuning:

```mermaid
flowchart LR
    subgraph "Data Processing"
        RawData["Raw Data"]
        Dataset["Dataset Classes"]
        DataLoader["Data Loaders"]
        BatchProcessor["Batch Processing"]
    end
    
    subgraph "Pre-training"
        PretrainModel["Pre-training Models"]
        SavedModel["Saved Pre-trained Model"]
    end
    
    subgraph "Fine-tuning"
        LoadModel["Load Pre-trained Model"]
        FineTuneModel["Fine-tune Model"]
        Evaluate["Evaluate Performance"]
    end
    
    RawData --> Dataset
    Dataset --> DataLoader
    DataLoader --> BatchProcessor
    BatchProcessor --> PretrainModel
    PretrainModel --> SavedModel
    SavedModel --> LoadModel
    LoadModel --> FineTuneModel
    FineTuneModel --> Evaluate
```

Sources: [README.md:41-63]()

The data flow shows how:
1. Raw data is processed through dataset classes, data loaders, and batch processors
2. Processed data is used for pre-training models
3. Pre-trained models are saved and later loaded for fine-tuning
4. Fine-tuned models are evaluated on downstream tasks

## 3. GNN Model Architecture

The GNN models in this system follow a hierarchical structure based on the message passing paradigm. The following diagram illustrates this hierarchy:

```mermaid
classDiagram
    class MessagePassing {
        +propagate()
        +message()
        +update()
    }
    
    class GINConv {
        +forward(x, edge_index, edge_attr)
        +message(x_j, edge_attr)
        +update(aggr_out)
    }
    
    class GCNConv {
        +forward(x, edge_index, edge_attr)
        +message(x_j, edge_attr, norm)
        +norm(edge_index, num_nodes, dtype)
    }
    
    class GATConv {
        +forward(x, edge_index, edge_attr)
        +message(edge_index, x_i, x_j, edge_attr)
        +update(aggr_out)
    }
    
    class GraphSAGEConv {
        +forward(x, edge_index, edge_attr)
        +message(x_j, edge_attr)
        +update(aggr_out)
    }
    
    class GNN {
        +num_layer
        +emb_dim
        +JK
        +drop_ratio
        +forward(x, edge_index, edge_attr)
    }
    
    class GNN_graphpred {
        +num_tasks
        +graph_pooling
        +from_pretrained(model_file)
        +forward(data)
    }
    
    MessagePassing <|-- GINConv
    MessagePassing <|-- GCNConv
    MessagePassing <|-- GATConv
    MessagePassing <|-- GraphSAGEConv
    GNN *-- GINConv : uses
    GNN *-- GCNConv : uses
    GNN *-- GATConv : uses
    GNN *-- GraphSAGEConv : uses
    GNN <|-- GNN_graphpred
```

Sources: [bio/model.py:11-347]()

The model architecture consists of:
1. Base `MessagePassing` class that defines the core message passing mechanism
2. Different GNN convolutional layers (`GINConv`, `GCNConv`, `GATConv`, `GraphSAGEConv`) that extend the message passing functionality
3. `GNN` class that composes multiple convolutional layers for node representation
4. `GNN_graphpred` class that extends `GNN` for graph-level prediction tasks

## 4. Data Handling Components

The system uses specialized data handling components to process graph data efficiently:

```mermaid
flowchart LR
    subgraph "Data Classes"
        DataClasses["Data Classes"]
        DataClasses --> BatchFinetune["BatchFinetune"]
        DataClasses --> BatchMasking["BatchMasking"]
        DataClasses --> BatchAE["BatchAE"]
        DataClasses --> BatchSubstructContext["BatchSubstructContext"]
    end
    
    subgraph "Data Loaders"
        Loaders["Data Loaders"]
        Loaders --> DataLoaderFinetune["DataLoaderFinetune"]
        Loaders --> DataLoaderMasking["DataLoaderMasking"]
        Loaders --> DataLoaderAE["DataLoaderAE"]
        Loaders --> DataLoaderSubstructContext["DataLoaderSubstructContext"]
    end
    
    BatchFinetune --> DataLoaderFinetune
    BatchMasking --> DataLoaderMasking
    BatchAE --> DataLoaderAE
    BatchSubstructContext --> DataLoaderSubstructContext
```

Sources: [bio/batch.py:1-284](), [bio/dataloader.py:1-86]()

Each pre-training strategy requires specific batch processing and data loading mechanisms:
1. `BatchFinetune` and `DataLoaderFinetune` for fine-tuning tasks
2. `BatchMasking` and `DataLoaderMasking` for masking-based pre-training
3. `BatchAE` and `DataLoaderAE` for autoencoder-based pre-training
4. `BatchSubstructContext` and `DataLoaderSubstructContext` for context prediction pre-training

## 5. Pre-training Strategy Implementation

The following diagram shows how different pre-training strategies are implemented and how they relate to the GNN models:

```mermaid
flowchart TD
    subgraph "Self-supervised Pre-training"
        ContextPred["Context Prediction\npretrain_contextpred.py"]
        Masking["Masking\npretrain_masking.py"]
        EdgePred["Edge Prediction\npretrain_edgepred.py"]
        DGI["Deep Graph InfoMax\npretrain_deepgraphinfomax.py"]
    end
    
    subgraph "Supervised Pre-training"
        SupervisedPT["Supervised Learning\npretrain_supervised.py"]
    end
    
    subgraph "Models"
        ModelLayer["GNN Models"]
        ModelLayer --> GIN["GIN Models"]
        ModelLayer --> GCN["GCN Models"]
        ModelLayer --> GAT["GAT Models"]
        ModelLayer --> GraphSAGE["GraphSAGE Models"]
    end
    
    ContextPred --> ModelLayer
    Masking --> ModelLayer
    EdgePred --> ModelLayer
    DGI --> ModelLayer
    SupervisedPT --> ModelLayer
    
    ModelLayer --> SavedModels["Saved Pre-trained Models"]
```

Sources: [README.md:44-57]()

The pre-training strategies are implemented as separate scripts that:
1. Load and process data in strategy-specific ways
2. Define the pre-training objectives
3. Train GNN models according to these objectives
4. Save the resulting pre-trained models for later fine-tuning

## 6. Fine-tuning Architecture

The fine-tuning process leverages pre-trained models for downstream tasks:

```mermaid
flowchart TD
    PretrainedModels["Pre-trained Models"] --> FineTuneProcess["Fine-tuning Process\n(finetune.py)"]
    
    subgraph "Fine-tuning Components"
        FineTuneProcess --> ModelLoading["Model Loading\nGNN_graphpred.from_pretrained()"]
        ModelLoading --> TaskSpecificTuning["Task-specific Tuning"]
        TaskSpecificTuning --> Evaluation["Performance Evaluation"]
    end
    
    subgraph "Experimental Pipeline"
        FineTuneTune["finetune_tune.sh"]
    end
    
    FineTuneTune --> FineTuneProcess
```

Sources: [README.md:59-62](), [bio/model.py:335-337]()

The fine-tuning architecture consists of:
1. Loading pre-trained models using the `from_pretrained` method
2. Fine-tuning these models on specific downstream tasks
3. Evaluating performance on test data
4. An experimental pipeline (`finetune_tune.sh`) for running multiple fine-tuning experiments

## 7. Integration Between Pre-training and Fine-tuning

The following diagram shows how pre-training and fine-tuning components integrate:

```mermaid
flowchart LR
    subgraph "Pre-training Pipeline"
        PretrainStrategies["Pre-training Strategies"] --> PretrainedModel["Pre-trained Model"]
        PretrainedModel --> SaveModel["Save Model\n(OUTPUT_MODEL_PATH)"]
    end
    
    subgraph "Fine-tuning Pipeline"
        LoadModel["Load Model\n(INPUT_MODEL_PATH)"] --> FineTune["Fine-tune\n(finetune.py)"]
        FineTune --> DownstreamTask["Downstream Task\n(DOWNSTREAM_DATASET)"]
        DownstreamTask --> SaveResults["Save Results\n(OUTPUT_FILE_PATH)"]
    end
    
    SaveModel -- "Model Checkpoint" --> LoadModel
```

Sources: [README.md:44-63]()

The integration between pre-training and fine-tuning involves:
1. Saving pre-trained models to a specified path (`OUTPUT_MODEL_PATH`)
2. Loading these models during fine-tuning from the specified path (`INPUT_MODEL_PATH`)
3. Fine-tuning the loaded models on specific downstream datasets (`DOWNSTREAM_DATASET`)
4. Saving the fine-tuning results to a specified path (`OUTPUT_FILE_PATH`)

## 8. System Workflow

The complete system workflow is illustrated in the following diagram:

```mermaid
flowchart TD
    DataSources["Data Sources\n(Chemistry and Biology)"] --> Datasets["Dataset Classes"]
    Datasets --> DataLoaders["Data Loaders"]
    DataLoaders --> BatchProcessors["Batch Processors"]
    
    BatchProcessors --> |"Self-supervised"| SelfSupervised["Self-supervised Pre-training"]
    BatchProcessors --> |"Supervised"| Supervised["Supervised Pre-training"]
    
    SelfSupervised --> PretrainedModels["Pre-trained Models"]
    Supervised --> PretrainedModels
    
    PretrainedModels --> FineTuning["Fine-tuning\n(finetune.py)"]
    FineTuning --> Evaluation["Performance Evaluation"]
    
    ExperimentalPipeline["Experimental Pipeline\n(finetune_tune.sh)"] --> FineTuning
```

Sources: [README.md:1-70]()

The workflow shows how:
1. Data sources are processed through dataset classes, data loaders, and batch processors
2. Processed data is used for either self-supervised or supervised pre-training
3. Pre-trained models are fine-tuned for downstream tasks
4. Performance is evaluated on these tasks
5. An experimental pipeline coordinates multiple fine-tuning experiments

## Summary

The Pre-train GNNs system implements a modular architecture that separates data handling, model definition, pre-training strategies, and fine-tuning components. This modularity allows for flexibility in combining different pre-training approaches with different GNN architectures, and applying them to various downstream tasks in both chemistry and biology domains.

The core components of the system are:
1. GNN model implementations (GIN, GCN, GAT, GraphSAGE)
2. Pre-training strategy implementations (context prediction, masking, edge prediction, deep graph infomax, supervised)
3. Specialized data handling components for graph data
4. Fine-tuning pipeline for downstream tasks

This architecture enables researchers to experiment with different pre-training strategies and evaluate their effectiveness on various downstream tasks in graph representation learning.