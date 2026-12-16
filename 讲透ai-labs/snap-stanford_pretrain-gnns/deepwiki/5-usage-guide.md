<!-- source: DeepWiki mcp.deepwiki.com · repo snap-stanford/pretrain-gnns · page 5 Usage Guide · fetched 2026-11-19 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bio/finetune.py](bio/finetune.py)
- [bio/finetune_tune.sh](bio/finetune_tune.sh)

</details>



This document provides practical instructions for using the pretrain-gnns repository to pre-train Graph Neural Networks (GNNs) and fine-tune them on downstream tasks. It covers how to set up your environment, run pre-training with different strategies, utilize pre-trained models, and fine-tune models for specific applications.

For a high-level overview of the repository, see [Overview](#1). For detailed information about the pre-training strategies implemented in this repository, see [Pre-training Strategies](#2).

## Installation and Setup

Before you can use the repository, you need to install the required Python packages and download the necessary datasets.

### Prerequisites

The repository requires Python 3.7 and the following packages:

```
pytorch                   1.0.1
torch-cluster             1.2.4              
torch-geometric           1.0.3
torch-scatter             1.1.2 
torch-sparse              0.2.4
torch-spline-conv         1.0.6
rdkit                     2019.03.1.0
tqdm                      4.31.1
tensorboardx              1.6
```

### Dataset Download

Two primary datasets are used in this repository:

1. **Chemistry Dataset**: Download from the link provided in the README, unzip, and place under the `chem/` directory.
2. **Biology Dataset**: Download from the link provided in the README, unzip, and place under the `bio/` directory.

```mermaid
flowchart TD
    subgraph "Setup Process"
        install["Install Required Packages"] --> download["Download Datasets"]
        download --> unzip["Unzip Files"]
        unzip --> place["Place Under Respective Directories"]
        place --> ready["Ready for Pre-training and Fine-tuning"]
    end
```

Sources: [README.md:21-39]()

## Pre-training GNNs

The repository implements several pre-training strategies for GNNs. Each strategy has its own script that can be run to pre-train a model.

### Self-supervised Pre-training

Four self-supervised pre-training methods are available:

1. **Context Prediction**:
```
python pretrain_contextpred.py --output_model_file OUTPUT_MODEL_PATH
```

2. **Masking**:
```
python pretrain_masking.py --output_model_file OUTPUT_MODEL_PATH
```

3. **Edge Prediction**:
```
python pretrain_edgepred.py --output_model_file OUTPUT_MODEL_PATH
```

4. **Deep Graph InfoMax**:
```
python pretrain_deepgraphinfomax.py --output_model_file OUTPUT_MODEL_PATH
```

Each command will save the pre-trained model to the specified `OUTPUT_MODEL_PATH`.

### Supervised Pre-training

After self-supervised pre-training, you can further refine your model with supervised pre-training:

```
python pretrain_supervised.py --output_model_file OUTPUT_MODEL_PATH --input_model_file INPUT_MODEL_PATH
```

This command loads a self-supervised pre-trained model from `INPUT_MODEL_PATH`, performs supervised pre-training, and saves the resulting model to `OUTPUT_MODEL_PATH`.

```mermaid
flowchart TB
    subgraph "Pre-training Workflow"
        raw["Raw Dataset"] --> self["Self-supervised Pre-training"]
        self --> supervised["Supervised Pre-training (Optional)"]
        supervised --> pretrained["Pre-trained Model"]
        
        subgraph "Self-supervised Methods"
            context["Context Prediction (pretrain_contextpred.py)"]
            masking["Masking (pretrain_masking.py)"]
            edge["Edge Prediction (pretrain_edgepred.py)"]
            infomax["Deep Graph InfoMax (pretrain_deepgraphinfomax.py)"]
        end
        
        self --- context
        self --- masking
        self --- edge
        self --- infomax
    end
```

Sources: [README.md:41-57]()

## Fine-tuning for Downstream Tasks

Once you have a pre-trained model, you can fine-tune it on specific downstream tasks.

### Basic Fine-tuning

To fine-tune a pre-trained model:

```
python finetune.py --model_file INPUT_MODEL_PATH --dataset DOWNSTREAM_DATASET --filename OUTPUT_FILE_PATH
```

This command will:
1. Load the pre-trained model from `INPUT_MODEL_PATH`
2. Fine-tune it on the specified `DOWNSTREAM_DATASET`
3. Save the results to `OUTPUT_FILE_PATH`

### Additional Fine-tuning Parameters

The fine-tuning script supports numerous parameters to customize the training process:

- `--device`: Specify which GPU to use (default: 0)
- `--batch_size`: Input batch size (default: 32)
- `--epochs`: Number of training epochs (default: 50)
- `--lr`: Learning rate (default: 0.001)
- `--num_layer`: Number of GNN message passing layers (default: 5)
- `--emb_dim`: Embedding dimensions (default: 300)
- `--gnn_type`: Type of GNN architecture (default: "gin", options include "gcn", "gat", "graphsage")
- `--split`: How to split the dataset (options: "random", "species")

### Fine-tuning Workflow

```mermaid
flowchart TD
    subgraph "Fine-tuning Process"
        load["Load Pre-trained Model"] --> split["Split Dataset"]
        split --> train["Train Model"]
        train --> eval["Evaluate Performance"]
        eval --> save["Save Results"]
    end
    
    subgraph "Model Classes"
        gnn["GNN - Base Class"]
        gnn_graphpred["GNN_graphpred - For Graph Prediction"]
        gnn --> gnn_graphpred
    end
    
    subgraph "Key Functions"
        train_func["train() - Training Loop"] 
        eval_func["eval() - Evaluation with ROC-AUC"]
    end
    
    load --> gnn_graphpred
    gnn_graphpred --> train_func
    train_func --> eval_func
```

Sources: [bio/finetune.py:1-205](), [README.md:59-63]()

## Using the Automated Fine-tuning Pipeline

The repository includes a shell script to automate fine-tuning experiments with different pre-trained models.

### Running the Fine-tuning Pipeline

To run the automated fine-tuning pipeline:

```
sh finetune_tune.sh SEED DEVICE
```

Where:
- `SEED` is a random seed (0-9)
- `DEVICE` specifies the GPU ID to use

This script will:
1. Fine-tune various pre-trained GIN models (using different pre-training strategies)
2. Fine-tune models with no pre-training for comparison
3. Fine-tune models based on other GNN architectures (GCN, GAT, GraphSAGE)

```mermaid
flowchart LR
    subgraph "finetune_tune.sh Pipeline"
        direction TD
        seed["Random Seed"] --> script["finetune_tune.sh"]
        device["GPU Device"] --> script
        
        script --> gin["GIN Models"]
        script --> other["Other GNN Models"]
        
        gin --> gin_unsup["Self-supervised Pre-training Models"]
        gin --> gin_sup["Supervised Pre-training Models"]
        gin --> gin_nopre["No Pre-training Baseline"]
        
        other --> gcn["GCN Models"]
        other --> gat["GAT Models"]
        other --> sage["GraphSAGE Models"]
        
        gin_unsup --> eval["Evaluation & Comparison"]
        gin_sup --> eval
        gin_nopre --> eval
        gcn --> eval
        gat --> eval
        sage --> eval
    end
```

Sources: [bio/finetune_tune.sh:1-28](), [README.md:68-69]()

## Using Pre-trained Models

The repository provides pre-trained models that can be directly used in your applications.

### Available Pre-trained Models

Pre-trained models are available in:
- `model_gin/`: Contains GIN models pre-trained with different strategies
- `model_architecture/`: Contains models based on other architectures (GCN, GAT, GraphSAGE)

Both directories contain models for chemistry (`chem/`) and biology (`bio/`) applications.

### Loading a Pre-trained Model

To load a pre-trained model in your code:

```python
# Initialize a GNN_graphpred model
model = GNN_graphpred(num_layer, emb_dim, num_tasks, JK=JK, 
                      drop_ratio=dropout_ratio, 
                      graph_pooling=graph_pooling, 
                      gnn_type=gnn_type)

# Load the pre-trained weights
model.from_pretrained('path/to/pretrained/model.pth')
```

This is implemented in the fine-tuning script where the pre-trained model is loaded if `model_file` is specified:

```python
if not args.model_file == "":
    model.from_pretrained(args.model_file)
```

Sources: [bio/finetune.py:141-142](), [README.md:65-66]()

## Training Performance Monitoring

The fine-tuning process stores training, validation, and test performance metrics, which can be useful for analyzing model behavior and comparing different pre-training strategies.

### Saved Performance Data

Performance metrics are saved in:
```
result/finetune_seed{SEED}/{MODEL_NAME}
```

For random split evaluation, the saved data includes:
- Training accuracy
- Validation accuracy
- Test accuracy

For species split evaluation, the saved data includes:
- Training accuracy
- Validation accuracy
- "Easy" test accuracy
- "Hard" test accuracy (for evaluating generalization to dissimilar species)

```mermaid
flowchart TD
    subgraph "Performance Monitoring"
        train["Training Loop"] --> metrics["Collect Metrics"]
        metrics --> store["Store Performance Data"]
        
        subgraph "Saved Metrics"
            train_acc["Training Accuracy"]
            val_acc["Validation Accuracy"]
            test_acc["Test Accuracy"]
            test_easy["Easy Test Accuracy (Species Split)"]
            test_hard["Hard Test Accuracy (Species Split)"]
        end
        
        store --> train_acc
        store --> val_acc
        store --> test_acc
        store --> test_easy
        store --> test_hard
    end
```

Sources: [bio/finetune.py:194-201]()

## Summary of Common Workflows

Here's a summary of the most common workflows when using this repository:

1. **Pre-train and Fine-tune Workflow**:
   - Run self-supervised pre-training
   - Optionally run supervised pre-training
   - Fine-tune on downstream task
   - Evaluate performance

2. **Experiment Comparison Workflow**:
   - Pre-train multiple models with different strategies
   - Fine-tune each model on the same downstream task
   - Compare performance metrics to identify the best strategy

3. **Using Pre-trained Models Workflow**:
   - Load provided pre-trained model
   - Fine-tune for your specific application
   - Apply to your dataset

This usage guide should help you navigate the repository and make the most of its capabilities for pre-training and fine-tuning GNNs on graph-structured data.

---

