<!-- source: DeepWiki mcp.deepwiki.com · repo snap-stanford/pretrain-gnns · page 3 Fine-tuning Pipeline · fetched 2026-11-19 -->

# Fine-tuning Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bio/finetune.py](bio/finetune.py)
- [bio/finetune_tune.sh](bio/finetune_tune.sh)

</details>



## Purpose and Scope

This page documents the fine-tuning pipeline within the pre-train-gnns framework, which enables the adaptation of pre-trained Graph Neural Networks (GNNs) to specific downstream tasks. The fine-tuning pipeline allows researchers to leverage knowledge gained during pre-training to improve performance on task-specific datasets with limited labeled data. For information about pre-training strategies themselves, see [Pre-training Strategies](#2).

## Fine-tuning Process Overview

The fine-tuning process takes a pre-trained GNN model and adapts it to a downstream task through supervised learning on a specific dataset. This process typically performs better than training a model from scratch, especially when labeled data is limited.

```mermaid
flowchart LR
    subgraph "Fine-tuning Pipeline"
        direction TB
        A["Pre-trained Model"] --> B["Load Model"]
        B --> C["Fine-tune on Downstream Task"]
        C --> D["Evaluate Performance"]
        D --> E["Save Results"]
    end
    
    F["Downstream Dataset"] --> C
```

Sources: [README.md:59-63](), [bio/finetune.py:67-70]()

## Code Architecture

The fine-tuning pipeline is implemented through several key components that handle model loading, dataset preparation, training, and evaluation:

```mermaid
classDiagram
    class Finetune{
        +train()
        +eval()
        +main()
    }
    
    class GNN_graphpred{
        +from_pretrained()
        +forward()
    }
    
    class DataLoaderFinetune{
        +batch_size
        +shuffle
    }
    
    class BioDataset{
        +load()
        +process()
    }
    
    class Splitters{
        +random_split()
        +species_split()
    }
    
    Finetune --> GNN_graphpred: uses
    Finetune --> DataLoaderFinetune: uses
    Finetune --> BioDataset: uses
    Finetune --> Splitters: uses
```

Sources: [bio/finetune.py:1-19](), [bio/finetune.py:138-144]()

## Fine-tuning Workflow

### 1. Loading a Pre-trained Model

The fine-tuning process begins by instantiating a GNN model and loading pre-trained weights:

```mermaid
flowchart TB
    A["Initialize GNN_graphpred Model"] --> B["Check if Pre-trained Model Exists"]
    B -->|"Yes"| C["Load Pre-trained Weights via from_pretrained()"]
    B -->|"No"| D["Start with Random Initialization"]
    C --> E["Move Model to Device (CPU/GPU)"]
    D --> E
```

The model loading is handled by the `from_pretrained` method which loads the saved state dictionary:

Sources: [bio/finetune.py:138-144]()

### 2. Dataset Preparation

The pipeline supports different dataset splitting strategies to evaluate model generalization:

```mermaid
flowchart TB
    A["Load Dataset"] --> B{"Splitting Strategy?"}
    B -->|"Random"| C["random_split()"]
    B -->|"Species"| D["species_split()"]
    C --> E["Train/Val/Test Sets"]
    D --> F["Train/Val Sets"] 
    D --> G["Test Sets (Easy/Hard)"]
    F --> H["DataLoaderFinetune"]
    G --> H
    E --> H
```

Two splitting strategies are available:
- **Random splitting**: Standard random division into train/validation/test sets
- **Species splitting**: More challenging evaluation where test species differ from training species

Sources: [bio/finetune.py:107-133]()

### 3. Training Process

The training loop consists of:

```mermaid
flowchart TB
    A["For each epoch"] --> B["Train one epoch"]
    B --> C["Evaluate on validation set"]
    C --> D["Optionally evaluate on test set(s)"]
    D --> E["Record metrics"]
    E --> A
    A -->|"After all epochs"| F["Save results"]
```

Each training epoch processes batches of graphs, computes predictions, calculates loss, and updates model parameters:

Sources: [bio/finetune.py:25-38](), [bio/finetune.py:165-202]()

### 4. Evaluation

Evaluation is performed using ROC-AUC for binary classification tasks:

```mermaid
flowchart TB
    A["Run model in eval mode"] --> B["Process each batch"]
    B --> C["Store predictions and true labels"]
    C --> D["Calculate ROC-AUC per task"]
    D --> E["Return average performance"]
```

Sources: [bio/finetune.py:40-65]()

## Command-line Interface

The fine-tuning pipeline can be executed from the command line with various parameters:

```
python finetune.py --model_file INPUT_MODEL_PATH --dataset DOWNSTREAM_DATASET --filename OUTPUT_FILE_PATH
```

Key parameters include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| --model_file | Path to pre-trained model file | '' (none) |
| --batch_size | Batch size for training | 32 |
| --epochs | Number of training epochs | 50 |
| --lr | Learning rate | 0.001 |
| --num_layer | Number of GNN layers | 5 |
| --emb_dim | Embedding dimension | 300 |
| --gnn_type | GNN architecture (gin, gcn, gat, graphsage) | gin |
| --split | Dataset splitting strategy (random or species) | species |
| --filename | Output filename for results | '' |

Sources: [bio/finetune.py:68-98](), [README.md:59-63]()

## Automated Experimental Pipeline

The repository includes a shell script (`finetune_tune.sh`) that automates the fine-tuning of multiple models with different pre-training strategies for experimental comparison:

```mermaid
flowchart TD
    A["finetune_tune.sh"] --> B["Fine-tune GIN Models"]
    A --> C["Fine-tune Other GNN Architectures"]
    
    subgraph "GIN Models"
        B1["Self-supervised Pre-training\n(contextpred, infomax, edgepred, masking)"]
        B2["Supervised + Self-supervised"]
        B3["Supervised Only"]
        B4["No Pre-training (Random Init)"]
    end
    
    subgraph "Other Architectures"
        C1["GCN"]
        C2["GAT"]
        C3["GraphSAGE"]
    end
    
    B --> B1
    B --> B2
    B --> B3
    B --> B4
    
    C --> C1
    C --> C2
    C --> C3
```

This script:
1. Fine-tunes GIN models with different pre-training strategies
2. Fine-tunes models that use both supervised and self-supervised pre-training
3. Fine-tunes baseline models without pre-training
4. Compares different GNN architectures (GIN, GCN, GAT, GraphSAGE)

Sources: [bio/finetune_tune.sh:1-28](), [README.md:68-69]()

## Results Storage and Analysis

After fine-tuning, results are saved in a structured format:

```mermaid
flowchart LR
    A["Fine-tuning Results"] --> B["result/finetune_seed{seed}/"]
    B --> C["Pickle File with Metrics"]
    C --> D{"Split Type?"}
    D -->|"Random"| E["train, val, test metrics"]
    D -->|"Species"| F["train, val, test_easy, test_hard metrics"]
```

The saved results include training, validation, and test metrics across all epochs, allowing for analysis of model convergence and generalization.

Sources: [bio/finetune.py:194-201]()

## Practical Usage Example

To fine-tune a pre-trained GIN model that was pre-trained using the context prediction strategy:

```bash
python finetune.py --model_file model_gin/contextpred.pth --split species --filename gin_contextpred --epochs 50 --device 0 --gnn_type gin
```

To run a comprehensive comparison of different pre-training strategies with multiple random seeds:

```bash
sh finetune_tune.sh 0 0  # First 0 is the random seed, second 0 is the GPU ID
```

Sources: [README.md:59-69](), [bio/finetune_tune.sh:10-11]()

---

