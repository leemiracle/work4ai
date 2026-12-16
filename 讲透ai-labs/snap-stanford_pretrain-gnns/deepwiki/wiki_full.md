# Page: Overview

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

# Page: Pre-training Strategies

# Pre-training Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document details the different pre-training strategies implemented in the codebase for Graph Neural Networks (GNNs). Pre-training strategies are techniques used to train graph neural networks on large datasets before fine-tuning them on specific downstream tasks, similar to how language models are pre-trained before fine-tuning. This page covers both self-supervised and supervised pre-training approaches available in the repository. For information about the fine-tuning process, see [Fine-tuning Pipeline](#3).

## Overview of Pre-training Strategies

The repository implements five main pre-training strategies:

```mermaid
flowchart TD
    subgraph "Pre-training Strategies"
        direction LR
        subgraph "Self-supervised"
            context["Context Prediction<br>pretrain_contextpred.py"]
            masking["Masking<br>pretrain_masking.py"]
            edge["Edge Prediction<br>pretrain_edgepred.py"]
            dgi["Deep Graph InfoMax<br>pretrain_deepgraphinfomax.py"]
        end
        
        subgraph "Supervised"
            supervised["Supervised Learning<br>pretrain_supervised.py"]
        end
    end
    
    graph["Graph Data"] --> Self-supervised
    graph --> Supervised
    
    Self-supervised --> pretrained["Pre-trained GNN Model"]
    Supervised --> pretrained
    
    pretrained --> finetune["Fine-tuning<br>for Downstream Tasks"]
```

Sources: [README.md:44-57]()

## Self-supervised Pre-training Strategies

### 1. Context Prediction

Context prediction is a self-supervised learning strategy where the model learns to predict the surrounding graph structure (context) of a given subgraph. This strategy helps the model learn structural representations of graphs.

#### Implementation and Usage
```
python pretrain_contextpred.py --output_model_file OUTPUT_MODEL_PATH
```

This command trains a GNN using the context prediction strategy and saves the pre-trained model to the specified output path.

Sources: [README.md:46]()

### 2. Masking

The masking strategy involves randomly masking attributes of nodes or edges in the graph and training the model to predict these masked attributes. This approach is inspired by BERT's masked language modeling in NLP.

```mermaid
graph LR
    A["Original Graph"] --> B["Mask Node/Edge<br>Attributes"]
    B --> C["GNN Encoder"]
    C --> D["Prediction Layer"]
    D --> E["Predict Masked<br>Attributes"]
    E --> F["Compare with<br>Original Values"]
```

#### Implementation and Usage
```
python pretrain_masking.py --output_model_file OUTPUT_MODEL_PATH
```

This command trains a GNN using the masking strategy and saves the pre-trained model to the specified path.

Sources: [README.md:47]()

### 3. Edge Prediction

Edge prediction involves training the model to predict whether an edge exists between two nodes in the graph. This helps the model learn meaningful node embeddings that capture the graph's connectivity patterns.

```mermaid
graph TD
    A["Input Graph"] --> B["Remove Some Edges"]
    B --> C["GNN Encoder"]
    C --> D["Node Embeddings"]
    D --> E["Edge Prediction<br>Layer"]
    E --> F["Predict Existence<br>of Missing Edges"]
```

#### Implementation and Usage
```
python pretrain_edgepred.py --output_model_file OUTPUT_MODEL_PATH
```

This command trains a GNN using the edge prediction strategy and saves the pre-trained model to the specified path.

Sources: [README.md:48]()

### 4. Deep Graph InfoMax

Deep Graph InfoMax (DGI) is a self-supervised learning technique that trains the model to maximize mutual information between node representations and graph-level representations. This strategy helps the model learn representations that capture both local and global graph properties.

```mermaid
graph TD
    A["Input Graph"] --> B["GNN Encoder"]
    B --> C["Node Embeddings"]
    C --> D["Graph-level<br>Embedding"]
    
    E["Corrupted Graph"] --> F["GNN Encoder<br>(Shared Weights)"]
    F --> G["Corrupted Node<br>Embeddings"]
    
    D --> H["Discriminator"]
    C --> H
    G --> H
    H --> I["Maximize Mutual<br>Information"]
```

#### Implementation and Usage
```
python pretrain_deepgraphinfomax.py --output_model_file OUTPUT_MODEL_PATH
```

This command trains a GNN using the Deep Graph InfoMax strategy and saves the pre-trained model to the specified path.

Sources: [README.md:49]()

## Supervised Pre-training

Unlike self-supervised strategies, supervised pre-training utilizes labeled data. The model is trained on a task with available labels, such as predicting molecular properties in chemistry datasets or protein functions in biology datasets.

```mermaid
graph TD
    A["Graph with Labels"] --> B["GNN Encoder"]
    B --> C["Graph Representation"]
    C --> D["Prediction Layer"]
    D --> E["Predicted Labels"]
    E --> F["Loss Calculation<br>with True Labels"]
    F --> G["Backpropagation"]
    G --> B
```

### Implementation and Usage
```
python pretrain_supervised.py --output_model_file OUTPUT_MODEL_PATH --input_model_file INPUT_MODEL_PATH
```

This command loads a model (optionally pre-trained using a self-supervised strategy) from the input path, further pre-trains it using supervised learning, and saves the resulting model to the output path. This allows for sequential pre-training strategies, where a model is first pre-trained with self-supervised learning and then further pre-trained with supervised learning.

Sources: [README.md:54-57]()

## Pre-training Process Flow

The following diagram illustrates the overall process flow for pre-training GNNs in this repository:

```mermaid
flowchart TD
    subgraph "Data Preparation"
        raw["Raw Graph Data<br>Chemistry/Biology"] --> dataset["Dataset Loading"]
    end
    
    subgraph "Self-supervised Pre-training"
        context["Context Prediction<br>pretrain_contextpred.py"]
        masking["Masking<br>pretrain_masking.py"]
        edge["Edge Prediction<br>pretrain_edgepred.py"]
        dgi["Deep Graph InfoMax<br>pretrain_deepgraphinfomax.py"]
    end
    
    subgraph "Supervised Pre-training"
        supervised["Supervised Learning<br>pretrain_supervised.py"]
    end
    
    dataset --> context
    dataset --> masking
    dataset --> edge
    dataset --> dgi
    dataset --> supervised
    
    context --> model["Pre-trained GNN Model"]
    masking --> model
    edge --> model
    dgi --> model
    supervised --> model
    
    model --> finetune["Fine-tuning<br>finetune.py"]
    finetune --> downstream["Downstream Tasks"]
```

Sources: [README.md:41-57]()

## Pre-trained Model Architectures

The repository primarily focuses on Graph Isomorphism Network (GIN) models, but also supports other GNN architectures. The following table summarizes the model architectures used for pre-training:

| Model Architecture | Description | Pre-trained Models Location |
|-------------------|-------------|----------------------------|
| GIN | Graph Isomorphism Network | `model_gin/` |
| Other Architectures | GCN, GAT, GraphSAGE, etc. | `model_architecture/` |

Each architecture is available for both chemistry and biology applications, providing flexibility for various downstream tasks.

Sources: [README.md:66]()

## Comparison of Pre-training Strategies

The following table provides a comparison of the different pre-training strategies implemented in the repository:

| Strategy | Type | Learning Objective | Implementation |
|----------|------|-------------------|----------------|
| Context Prediction | Self-supervised | Predict context graph structure around subgraphs | `pretrain_contextpred.py` |
| Masking | Self-supervised | Predict masked node/edge attributes | `pretrain_masking.py` |
| Edge Prediction | Self-supervised | Predict existence of edges between nodes | `pretrain_edgepred.py` |
| Deep Graph InfoMax | Self-supervised | Maximize mutual information between node and graph representations | `pretrain_deepgraphinfomax.py` |
| Supervised | Supervised | Predict known labels using supervised loss | `pretrain_supervised.py` |

Each strategy offers different advantages depending on the downstream task and the structure of the available data.

Sources: [README.md:44-57]()

## Integration with Fine-tuning

After pre-training, the models can be fine-tuned on specific downstream tasks. The pre-trained models serve as a starting point, providing learned representations that can help improve performance on tasks with limited labeled data.

```mermaid
sequenceDiagram
    participant P as "Pre-training"
    participant M as "Pre-trained Model"
    participant F as "Fine-tuning"
    participant D as "Downstream Task"
    
    P->>M: Save model weights
    Note over P,M: pretrain_*.py --output_model_file PATH
    M->>F: Load model weights
    Note over M,F: finetune.py --model_file PATH
    F->>D: Evaluate on downstream task
    Note over F,D: --dataset DATASET --filename RESULTS_PATH
```

The fine-tuning process and its pipeline are covered in detail in the [Fine-tuning Pipeline](#3) documentation.

Sources: [README.md:60-63]()

## Reproducing Experimental Results

The repository includes scripts to reproduce the experimental results reported in the associated research paper. The following command can be used:

```
sh finetune_tune.sh SEED DEVICE
```

Where `SEED` is a random seed (0-9) and `DEVICE` specifies the GPU ID. This script fine-tunes the pre-trained models on each downstream dataset, allowing for evaluation of the effectiveness of different pre-training strategies.

Sources: [README.md:69]()

---

# Page: Fine-tuning Pipeline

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

# Page: Biology Module

# Biology Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bio/loader.py](bio/loader.py)

</details>



## Purpose and Scope

The Biology Module is a specialized component within the pretrain-gnns system that handles biological network data for both pre-training and fine-tuning Graph Neural Networks (GNNs). This module provides functionality specific to biological datasets, including data loading, processing, and model implementations tailored for biological networks such as protein-protein interaction (PPI) networks. For information about pre-training strategies, see [Pre-training Strategies](#2), and for fine-tuning details, see [Fine-tuning Pipeline](#3).

## Module Architecture Overview

The Biology Module consists of several interconnected components that work together to support GNN training on biological networks.

```mermaid
graph TD
    subgraph "Biology Module Components"
        loader["loader.py<br/>PPI Network Data Loading"] --> batch["batch.py<br/>Custom Biological Batching"]
        batch --> dataloader["dataloader.py<br/>Bio Data Pipeline"]
        dataloader --> model["model.py<br/>Bio-specific GNN Implementations"]
        
        subgraph "Pre-trained Models"
            gin["GIN Models"]
            gcn["GCN Models"]
            gat["GAT Models"]
            sage["GraphSAGE Models"]
        end
        
        gin --> finetune["finetune.py<br/>Fine-tuning for Bio Tasks"]
        gcn --> finetune
        gat --> finetune
        sage --> finetune
        
        finetune_script["finetune_tune.sh<br/>Experiment Pipeline"] --> finetune
    end
```

Sources: [bio/loader.py:144-210](), [README.md:35-69]()

## Data Representation

The Biology Module represents biological networks using a specific graph data structure optimized for GNN processing.

```mermaid
classDiagram
    class "BioDataset" {
        +root: str
        +data_type: str
        +raw_file_names()
        +processed_file_names()
        +process()
    }
    
    class "GraphData" {
        +edge_index: Tensor
        +edge_attr: Tensor
        +x: Tensor
        +species_id: Tensor
        +center_node_idx: Tensor
        +go_target_downstream: Tensor
        +go_target_pretrain: Tensor
    }
    
    BioDataset --> GraphData : contains
```

Sources: [bio/loader.py:144-194]()

### Data Structure Details

The Biology Module uses PyTorch Geometric's `Data` objects to represent protein-protein interaction networks with the following key attributes:

| Attribute | Description |
|-----------|-------------|
| `edge_index` | Graph connectivity in COO format [2, num_edges] |
| `edge_attr` | Edge feature matrix [num_edges, 9] containing 7 edge types, self-loop flag, and mask flag |
| `x` | Node feature matrix (placeholder values) |
| `species_id` | Species identifier for the network |
| `center_node_idx` | Index of the center node in the ego graph |
| `go_target_downstream` | Gene Ontology target labels for downstream tasks |
| `go_target_pretrain` | Gene Ontology target labels for pre-training |

Sources: [bio/loader.py:15-117]()

## Data Loading and Processing

The module provides specialized functionality for loading and processing biological network data through its `BioDataset` class and conversion utilities.

### Dataset Types

The Biology Module supports two types of datasets:

- **Supervised**: Contains data from 8 labeled species (Arabidopsis thaliana, C. elegans, E. coli, Fruit fly, Human, Mouse, Yeast, and Zebrafish)
- **Unsupervised**: Contains the 8 labeled species plus 42 additional species with larger protein networks

Sources: [bio/loader.py:172-182]()

### Graph Conversion Process

```mermaid
flowchart LR
    nx_graph["NetworkX Graph<br/>(PPI Network)"] --> |"nx_to_graph_data_obj()"| data_obj["PyTorch Geometric Data<br/>(Training Format)"]
    data_obj --> |"graph_data_obj_to_nx()"| nx_graph
```

Sources: [bio/loader.py:15-142]()

## Network Representation

The Biology Module represents protein-protein interaction networks using the following structure:

```mermaid
graph TD
    subgraph "PPI Network Representation"
        node1["Protein Node 1<br/>(species_id.protein_id)"]
        node2["Protein Node 2"]
        node3["Protein Node 3"]
        node4["Protein Node 4"]
        
        node1 -- "Edge Features<br/>(w1,w2,w3,w4,w5,w6,w7)" --> node2
        node2 -- "Edge Features" --> node3
        node1 -- "Edge Features" --> node3
        node3 -- "Edge Features" --> node4
    end
    
    subgraph "Data Attributes"
        dir1["Node Features (x)"]
        dir2["Edge Index & Attributes"]
        dir3["Species ID"]
        dir4["GO Targets"]
    end
```

Sources: [bio/loader.py:54-69](), [bio/loader.py:77-115]()

## Integration with Pre-training and Fine-tuning

The Biology Module integrates with the overall pre-training and fine-tuning pipeline of the system:

```mermaid
flowchart TB
    bio_data["BioDataset<br/>(Supervised/Unsupervised)"] --> pretraining["Pre-training Phase"]
    
    pretraining --> |"Model Weights"| finetuning["Fine-tuning Phase"]
    
    subgraph "Pre-training Methods"
        context["Context Prediction"]
        masking["Masking"]
        edge_pred["Edge Prediction"]
        infomax["DeepGraphInfoMax"]
        supervised["Supervised Pre-training"]
    end
    
    pretraining --> context
    pretraining --> masking
    pretraining --> edge_pred
    pretraining --> infomax
    pretraining --> supervised
    
    subgraph "Model Architectures"
        gin["GIN"]
        gcn["GCN"]
        gat["GAT"]
        sage["GraphSAGE"]
    end
    
    context & masking & edge_pred & infomax & supervised --> gin & gcn & gat & sage
    
    gin & gcn & gat & sage --> finetuning
```

Sources: [README.md:44-63]()

## Using the Biology Module

The Biology Module is used in both pre-training and fine-tuning stages:

1. **Data Preparation**: Download biology dataset from the provided link and place it under the `bio/` directory
2. **Pre-training**: Use any of the pre-training scripts with the biology dataset
3. **Fine-tuning**: Load pre-trained models and fine-tune them on downstream biological tasks
4. **Experimentation**: Use the `finetune_tune.sh` script to run systematic experiments with different pre-training strategies

### Pre-trained Models

The repository provides pre-trained models for biological applications in `bio/model_gin/` and `bio/model_architecture/` directories. These models can be directly used for fine-tuning on downstream tasks or as starting points for further pre-training.

Sources: [README.md:35-41](), [README.md:65-69]()

## Key Implementation Notes

1. The biology data represents protein-protein interaction networks where nodes are proteins and edges represent different types of interactions.
2. Edge features include 7 different types of protein interactions (`w1` through `w7`).
3. For supervised learning, Gene Ontology (GO) annotations are used as node labels.
4. The module supports both undirected and directed graph representations.
5. The primary identifying information for proteins includes both species ID and protein ID.

Sources: [bio/loader.py:15-117](), [bio/loader.py:172-194]()

## Related Module Pages

For more detailed information about specific aspects of the Biology Module:
- [Data Handling in Bio Module](#4.1)
- [GNN Model Architectures](#4.2)
- [Pre-trained Bio Models](#4.3)

---

# Page: Data Handling in Bio Module

# Data Handling in Bio Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bio/batch.py](bio/batch.py)
- [bio/dataloader.py](bio/dataloader.py)
- [bio/loader.py](bio/loader.py)

</details>



## Purpose and Scope

This document describes the data handling components in the Bio Module, which is responsible for loading, processing, and batching biological graph data for pre-training and fine-tuning Graph Neural Networks (GNNs). The Bio Module's data handling focuses on working with protein-protein interaction (PPI) networks represented as graphs. For information about GNN model architectures used with this data, see [GNN Model Architectures](#4.2).

## Data Structure Overview

The data handling in the Bio Module consists of three main components:

1. **Dataset Class**: For loading and accessing biological data
2. **Conversion Functions**: For transforming between different graph representations 
3. **Custom Batching Mechanisms**: For handling different pre-training scenarios

### Data Architecture Diagram

```mermaid
graph TD
    subgraph "Data Loading"
        BioDataset["`**BioDataset**
        Loads biological graphs`"]
    end
    
    subgraph "Data Conversion"
        nx_to_graph_data_obj["`**nx_to_graph_data_obj**
        NetworkX to PyG conversion`"]
        graph_data_obj_to_nx["`**graph_data_obj_to_nx**
        PyG to NetworkX conversion`"]
    end
    
    subgraph "Data Batching"
        BatchFinetune["`**BatchFinetune**
        For fine-tuning tasks`"]
        BatchMasking["`**BatchMasking**
        For masking pre-training`"]
        BatchAE["`**BatchAE**
        For auto-encoder pre-training`"]
        BatchSubstructContext["`**BatchSubstructContext**
        For context pre-training`"]
    end
    
    subgraph "DataLoaders"
        DataLoaderFinetune["`**DataLoaderFinetune**
        Uses BatchFinetune`"]
        DataLoaderMasking["`**DataLoaderMasking**
        Uses BatchMasking`"]
        DataLoaderAE["`**DataLoaderAE**
        Uses BatchAE`"]
        DataLoaderSubstructContext["`**DataLoaderSubstructContext**
        Uses BatchSubstructContext`"]
    end
    
    BioDataset --> nx_to_graph_data_obj
    nx_to_graph_data_obj --> |"create PyG Data objects"| PyG["`**PyG Data objects**
    with edge_index, edge_attr, x, etc.`"]
    PyG --> |"batch for fine-tuning"| DataLoaderFinetune
    PyG --> |"batch for masking"| DataLoaderMasking
    PyG --> |"batch for edge prediction"| DataLoaderAE
    PyG --> |"batch for context prediction"| DataLoaderSubstructContext
    
    DataLoaderFinetune --> BatchFinetune
    DataLoaderMasking --> BatchMasking
    DataLoaderAE --> BatchAE
    DataLoaderSubstructContext --> BatchSubstructContext
```

Sources: [bio/loader.py:144-209](), [bio/dataloader.py:1-82](), [bio/batch.py:4-283]()

## BioDataset Class

The `BioDataset` class serves as the primary container for biological graph data. It inherits from PyTorch Geometric's `InMemoryDataset` class and manages two types of datasets:

1. **Supervised**: Contains 8 labeled species
2. **Unsupervised**: Contains the 8 labeled species plus 42 additional unlabeled species

```mermaid
classDiagram
    class InMemoryDataset {
        +processed_paths
        +raw_file_names()
        +processed_file_names()
        +download()
        +process()
    }
    
    class BioDataset {
        +root: str
        +data_type: str
        +raw_file_names()
        +processed_file_names()
        +download()
        +process()
    }
    
    InMemoryDataset <|-- BioDataset
```

The `BioDataset` constructor takes the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| root | str | Directory containing raw and processed data |
| data_type | str | Either 'supervised' or 'unsupervised' |
| empty | bool | If True, creates an empty dataset |
| transform | callable | Transform to apply to each data instance |
| pre_transform | callable | Transform to apply to entire dataset |
| pre_filter | callable | Filter to apply to dataset |

Sources: [bio/loader.py:144-209]()

## Data Conversion Functions

The Bio Module provides two key functions for converting between different graph representations:

### nx_to_graph_data_obj

This function converts a NetworkX graph to a PyTorch Geometric Data object. It handles the construction of node features, edge indices, and edge attributes.

#### Parameters and Return Value

| Parameter | Type | Description |
|-----------|------|-------------|
| g | NetworkX.Graph | Input NetworkX graph |
| center_id | int | Node ID of center node in ego graph |
| allowable_features_downstream | list | Possible GO function node features for downstream task |
| allowable_features_pretrain | list | Possible GO function node features for pretraining |
| node_id_to_go_labels | dict | Maps node IDs to GO labels |
| **Returns** | Data | PyTorch Geometric Data object |

The resulting Data object contains:
- `x` - Node feature matrix
- `edge_index` - Graph connectivity in COO format
- `edge_attr` - Edge feature matrix
- `species_id` - Species identifier
- `center_node_idx` - Index of center node
- `go_target_downstream` - GO function targets for downstream task (optional)
- `go_target_pretrain` - GO function targets for pretraining (optional)

Sources: [bio/loader.py:15-117]()

### graph_data_obj_to_nx

This function performs the reverse conversion, transforming a PyTorch Geometric Data object back to a NetworkX graph.

Sources: [bio/loader.py:119-142]()

## Custom Batching Mechanisms

The Bio Module implements custom batch classes for different training scenarios, all inheriting from PyTorch Geometric's `Data` class:

```mermaid
classDiagram
    class Data {
        +keys
        +__getitem__()
        +__setitem__()
    }
    
    class BatchFinetune {
        +batch: Tensor
        +from_data_list()
        +num_graphs
    }
    
    class BatchMasking {
        +batch: Tensor
        +from_data_list()
        +cumsum()
        +num_graphs
    }
    
    class BatchAE {
        +batch: Tensor
        +from_data_list()
        +cat_dim()
        +num_graphs
    }
    
    class BatchSubstructContext {
        +batch: Tensor
        +from_data_list()
        +cat_dim()
        +cumsum()
        +num_graphs
    }
    
    Data <|-- BatchFinetune
    Data <|-- BatchMasking
    Data <|-- BatchAE
    Data <|-- BatchSubstructContext
```

Sources: [bio/batch.py:4-283]()

### Batch Classes for Different Pre-training Strategies

Each batch class is designed for a specific pre-training or fine-tuning strategy:

| Batch Class | Purpose | Special Handling |
|-------------|---------|------------------|
| BatchFinetune | Fine-tuning pre-trained models | Center node indices |
| BatchMasking | Masking-based pre-training | Masked edge indices |
| BatchAE | Auto-encoder based pre-training | Negative edge indices |
| BatchSubstructContext | Context prediction pre-training | Substructure and context graph pairs |

The key method in each batch class is the static `from_data_list()` method, which combines multiple Data objects into a single batched object. The method handles:
1. Concatenating node and edge features
2. Properly adjusting node indices in edge_index
3. Creating a batch assignment vector
4. Specialized processing for specific training scenarios

Sources: [bio/batch.py:4-283]()

## Custom DataLoaders

The Bio Module provides custom DataLoader classes that utilize the batch classes:

```mermaid
flowchart LR
    subgraph "PyTorch DataLoader"
        torch.utils.data.DataLoader
    end
    
    subgraph "Bio Module DataLoaders"
        DataLoaderFinetune["`**DataLoaderFinetune**
        collate_fn: BatchFinetune.from_data_list`"]
        
        DataLoaderMasking["`**DataLoaderMasking**
        collate_fn: BatchMasking.from_data_list`"]
        
        DataLoaderAE["`**DataLoaderAE**
        collate_fn: BatchAE.from_data_list`"]
        
        DataLoaderSubstructContext["`**DataLoaderSubstructContext**
        collate_fn: BatchSubstructContext.from_data_list`"]
    end
    
    torch.utils.data.DataLoader --> DataLoaderFinetune
    torch.utils.data.DataLoader --> DataLoaderMasking
    torch.utils.data.DataLoader --> DataLoaderAE
    torch.utils.data.DataLoader --> DataLoaderSubstructContext
```

Each DataLoader inherits from `torch.utils.data.DataLoader` and overrides the `collate_fn` parameter with the corresponding batch class's `from_data_list` method:

```python
# Example from DataLoaderFinetune
def __init__(self, dataset, batch_size=1, shuffle=True, **kwargs):
    super(DataLoaderFinetune, self).__init__(
        dataset,
        batch_size,
        shuffle,
        collate_fn=lambda data_list: BatchFinetune.from_data_list(data_list),
        **kwargs)
```

Sources: [bio/dataloader.py:6-82]()

## Data Processing Flow

This diagram shows the complete data processing flow from raw data to model input:

```mermaid
flowchart TD
    subgraph "Data Loading"
        A["Raw PPI Data"] --> B["BioDataset"]
        B --> C["PyG Data Objects"]
    end
    
    subgraph "Data Processing"
        C --> D1["DataLoaderFinetune"]
        C --> D2["DataLoaderMasking"]
        C --> D3["DataLoaderAE"]
        C --> D4["DataLoaderSubstructContext"]
        
        D1 --> E1["BatchFinetune"]
        D2 --> E2["BatchMasking"]
        D3 --> E3["BatchAE"]
        D4 --> E4["BatchSubstructContext"]
    end
    
    subgraph "Model Training"
        E1 --> F1["Fine-tuning Models"]
        E2 --> F2["Masking Pre-training"]
        E3 --> F3["AutoEncoder Pre-training"]
        E4 --> F4["Context Pre-training"]
    end
```

Sources: [bio/loader.py:144-209](), [bio/dataloader.py:6-82](), [bio/batch.py:4-283]()

## Special Considerations for Biological Graphs

The data handling in the Bio Module addresses several challenges specific to biological graphs:

1. **Protein-Protein Interaction (PPI) Networks**: Biological graphs represent proteins as nodes and their interactions as edges
2. **Multi-species Data**: The dataset handles multiple species with different properties
3. **Center Node Focus**: Many tasks focus on a specific "center node" in each graph
4. **Gene Ontology (GO) Labels**: For supervised learning, nodes are labeled with GO terms

The data conversion and batching mechanisms are designed to preserve these biological features during processing.

## Integration with Training Pipeline

The data handling components seamlessly integrate with the pre-training and fine-tuning pipeline. The appropriate DataLoader is selected based on the training strategy:

| Training Strategy | DataLoader to Use |
|-------------------|-------------------|
| Fine-tuning | DataLoaderFinetune |
| Masking pre-training | DataLoaderMasking |
| Edge prediction pre-training | DataLoaderAE |
| Context prediction pre-training | DataLoaderSubstructContext |

For more information about how these components are used in the fine-tuning process, see [Fine-tuning Pipeline](#3).

Sources: [bio/dataloader.py:6-82]()

## Summary

The data handling in the Bio Module provides a comprehensive framework for working with biological graph data in GNN training. The custom batching and data loading mechanisms ensure that each pre-training strategy receives appropriately processed data, while maintaining the biological significance of the underlying graphs.

---

# Page: GNN Model Architectures

# GNN Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bio/model.py](bio/model.py)

</details>



## Purpose and Scope

This document describes the Graph Neural Network (GNN) architectures implemented in the biology module of the pretrain-GNNs codebase. It covers the various GNN layer types, their implementation details, and how they are structured into complete models for graph-level prediction tasks. For information about data handling in the biology module, see [Data Handling in Bio Module](#4.1), and for pre-trained models, see [Pre-trained Bio Models](#4.3).

## Message Passing Framework

All GNN implementations in this codebase are built on the message passing paradigm, where node features are updated through information exchange along edges.

```mermaid
flowchart TD
    subgraph "Message Passing Paradigm"
        direction LR
        node1["Node Features (x)"] -->|"Input"| msg["message()"]
        edge["Edge Features (edge_attr)"] -->|"Input"| msg
        edge_idx["Edge Indices (edge_index)"] -->|"Defines connections"| msg
        
        msg -->|"Messages from neighbors"| aggr["aggregate()"]
        aggr -->|"Aggregated messages"| upd["update()"]
        upd -->|"Updated features"| new["New Node Representation"]
    end
```

Sources: [bio/model.py:1-9]()

The codebase extends PyTorch Geometric's `MessagePassing` base class, which provides the framework for implementing message passing neural networks with the following key operations:

1. **Message creation**: Define messages to be sent along edges
2. **Aggregation**: Combine messages from neighboring nodes
3. **Update**: Update node representations based on aggregated messages

## GNN Layer Implementations

The biology module implements four common GNN layer types, each extending the `MessagePassing` class with different message and update functions.

### Layer Architecture Hierarchy

```mermaid
classDiagram
    class MessagePassing {
        +propagate()
        +message()
        +update()
    }
    MessagePassing <|-- GINConv
    MessagePassing <|-- GCNConv
    MessagePassing <|-- GATConv
    MessagePassing <|-- GraphSAGEConv
    
    class GNN {
        +num_layer
        +emb_dim
        +JK
        +forward()
    }
    
    GINConv --o GNN : "used by"
    GCNConv --o GNN : "used by"
    GATConv --o GNN : "used by"
    GraphSAGEConv --o GNN : "used by"
    
    class GNN_graphpred {
        +num_tasks
        +graph_pooling
        +from_pretrained()
    }
    
    GNN <|-- GNN_graphpred
```

Sources: [bio/model.py:11-225](), [bio/model.py:227-290](), [bio/model.py:293-347]()

### GINConv (Graph Isomorphism Network)

GINConv implements the Graph Isomorphism Network convolution, which is known for its expressive power in distinguishing different graph structures.

Key features:
- Multi-layer perceptron (MLP) for feature transformation
- Edge feature encoding
- Input node embedding for initial layer

```
x_updated = MLP( concat( x_node, edge_features ) )
```

Sources: [bio/model.py:11-58]()

### GCNConv (Graph Convolutional Network)

GCNConv implements the Graph Convolutional Network layer with normalized aggregation.

Key features:
- Linear transformation of node features
- Edge feature incorporation
- Normalization based on node degrees

```
x_updated = Linear(x) + normalized_aggregation(x_neighbors + edge_features)
```

Sources: [bio/model.py:61-115]()

### GATConv (Graph Attention Network)

GATConv implements attention-based message passing where attention coefficients determine the importance of neighbors.

Key features:
- Multi-head attention mechanism
- Learnable attention weights
- Edge feature incorporation

```
attention_scores = LeakyReLU( att * concat(x_i, x_j) )
x_updated = aggregate( attention_scores * transformed_neighbor_features )
```

Sources: [bio/model.py:117-180]()

### GraphSAGEConv

GraphSAGEConv implements the GraphSAGE (Sample and AggregatE) convolution layer.

Key features:
- Mean aggregation of neighborhood features
- Linear transformation
- L2 normalization of output features

```
x_updated = normalize( Linear(x) + mean(neighbors + edge_features) )
```

Sources: [bio/model.py:183-224]()

## GNN Models

The GNN layers are organized into complete models through two main classes:

### GNN Base Class

The `GNN` class implements a flexible GNN architecture that can use any of the four convolution types. It processes node features through multiple GNN layers and supports different types of layer connections.

Key components:
- Multiple GNN layers (`self.gnns`)
- ReLU activation and dropout between layers
- Jump Knowledge (JK) connections

Sources: [bio/model.py:227-290]()

### GNN_graphpred Class

The `GNN_graphpred` class extends `GNN` for graph-level prediction tasks, adding graph pooling mechanisms and prediction layers.

Key features:
- Graph pooling options (sum, mean, max, attention)
- Linear prediction layer
- Support for loading pre-trained models

Sources: [bio/model.py:293-347]()

## Model Architecture Detail

```mermaid
flowchart TD
    subgraph "Forward Pass in GNN_graphpred"
        input["Input: data.x, data.edge_index, data.edge_attr, data.batch"] --> gnn["GNN Forward Pass"]
        gnn --> node_rep["Node Representations"]
        
        node_rep --> pool["Graph Pooling\n(sum/mean/max/attention)"]
        node_rep --> center["Extract Center Node\nRepresentation"]
        
        pool --> concat["Concatenate\nPooled + Center Node"]
        center --> concat
        
        concat --> linear["Linear Prediction Layer"]
        linear --> output["Task Predictions"]
    end
```

Sources: [bio/model.py:338-347]()

### Model Configuration Parameters

The GNN implementations support various configuration options:

| Parameter | Description | Options |
|-----------|-------------|---------|
| `num_layer` | Number of GNN layers | Integer > 1 |
| `emb_dim` | Embedding dimension | Integer |
| `JK` | Jump Knowledge connections | "last", "sum" |
| `drop_ratio` | Dropout rate | Float [0,1] |
| `gnn_type` | Type of GNN layer | "gin", "gcn", "gat", "graphsage" |
| `graph_pooling` | Graph pooling method | "sum", "mean", "max", "attention" |

Sources: [bio/model.py:246-254](), [bio/model.py:308-315]()

### Layer Connectivity and Jump Knowledge

```mermaid
flowchart LR
    subgraph "Jump Knowledge (JK) Options"
        direction TB
        
        subgraph "last"
            l1["Layer 1"] --> l2["Layer 2"] --> l3["Layer 3"] --> lout["Output"]
        end
        
        subgraph "sum"
            s1["Layer 1"] --> s2["Layer 2"] --> s3["Layer 3"]
            s2 --> sout["Sum"]
            s3 --> sout
            sout --> sout2["Output"]
        end
    end
```

Sources: [bio/model.py:273-289]()

Jump Knowledge (JK) connections determine how the outputs from different layers are combined:

- `last`: Only the final layer's output is used
- `sum`: The outputs from all layers (except the input layer) are summed

This allows the model to adapt its effective receptive field size to the task.

## Creating and Using GNN Models

To create a model:

1. Instantiate the `GNN_graphpred` class with the desired configuration
2. Optionally load pre-trained weights using the `from_pretrained` method
3. Pass graph data through the model's forward method

Example usage pattern (not actual code):
```python
model = GNN_graphpred(
    num_layer=5,
    emb_dim=300,
    num_tasks=1,
    JK="last",
    graph_pooling="mean",
    gnn_type="gin"
)

# Optionally load pre-trained weights
model.from_pretrained("path/to/pretrained_model")

# Forward pass
output = model(data)
```

Sources: [bio/model.py:335-347]()

---

# Page: Pre-trained Bio Models

# Pre-trained Bio Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bio/finetune_tune.sh](bio/finetune_tune.sh)
- [bio/model_architecture/gat_masking.pth](bio/model_architecture/gat_masking.pth)
- [bio/model_architecture/gat_supervised_masking.pth](bio/model_architecture/gat_supervised_masking.pth)
- [bio/model_architecture/gcn_masking.pth](bio/model_architecture/gcn_masking.pth)
- [bio/model_architecture/gcn_supervised_masking.pth](bio/model_architecture/gcn_supervised_masking.pth)

</details>



This page documents the pre-trained Graph Neural Network (GNN) models available for biological applications in the repository. These models serve as starting points for fine-tuning on downstream biological tasks, potentially improving performance and reducing training time compared to training from scratch.

For information about pre-training strategies used to create these models, see [Pre-training Strategies](#2). For details on the fine-tuning process, see [Fine-tuning Pipeline](#3).

## Overview of Available Models

The repository provides multiple pre-trained GNN models for biological applications, varying in architecture type and pre-training strategy. These models can be loaded and fine-tuned for specific biological tasks without requiring complete retraining.

```mermaid
graph TD
    subgraph "Pre-training Strategies"
        context["Context Prediction"]
        masking["Masking"]
        edge["Edge Prediction"]
        infomax["Deep Graph InfoMax"]
        supervised["Supervised Learning"]
    end
    
    subgraph "GNN Architectures"
        gin["GIN (Graph Isomorphism Network)"]
        gcn["GCN (Graph Convolutional Network)"]
        gat["GAT (Graph Attention Network)"]
        sage["GraphSAGE"]
    end
    
    subgraph "Pre-trained Models"
        gin_models["GIN Models in model_gin/ directory"]
        other_models["Other Architectures in model_architecture/ directory"]
    end
    
    context --> gin_models
    masking --> gin_models
    edge --> gin_models
    infomax --> gin_models
    supervised --> gin_models
    
    gin --> gin_models
    
    gcn --> other_models
    gat --> other_models
    sage --> other_models
    
    supervised --> other_models
    masking --> other_models
```

Sources: [bio/finetune_tune.sh:1-28](), [bio/model_architecture/gat_masking.pth](), [bio/model_architecture/gat_supervised_masking.pth]()

## Model Architecture and Organization

The pre-trained models are organized based on architecture type and pre-training strategy, with consistent naming conventions that make it easy to identify the characteristics of each model.

### Model Naming Convention

```mermaid
flowchart TD
    subgraph "GIN Models (in model_gin/ directory)"
        A["contextpred.pth"] 
        B["masking.pth"]
        C["edgepred.pth"]
        D["infomax.pth"]
        E["supervised.pth"]
        F["supervised_contextpred.pth"]
        G["supervised_masking.pth"]
        H["supervised_edgepred.pth"]
        I["supervised_infomax.pth"]
    end
    
    subgraph "Other Architectures (in model_architecture/ directory)"
        J["gcn_supervised_masking.pth"]
        K["gat_supervised_masking.pth"]
        L["graphsage_supervised_masking.pth"]
    end
    
    subgraph "Naming Pattern"
        M["[architecture]_[pretraining strategy].pth"]
        N["supervised_[pretraining strategy].pth"]
    end
    
    M --> A
    M --> B
    M --> C
    M --> D
    N --> F
    N --> G
    N --> H
    N --> I
    M --> J
    M --> K
    M --> L
```

Sources: [bio/finetune_tune.sh:6-13](), [bio/finetune_tune.sh:24-27]()

### Model Structure

The pre-trained models contain serialized PyTorch model parameters. Each model consists of multiple GNN layers with architecture-specific components:

- **GAT Models**: Include attention mechanisms, linear transformations, and edge encoders
- **GCN Models**: Include convolutional layers and normalization components
- **GraphSAGE Models**: Include aggregation and combination functions
- **GIN Models**: Include MLPs and message passing components

For example, the GAT model structure contains these components for each layer (where n ranges from 0 to 4):

- `gnns.n.att`: Attention weights 
- `gnns.n.bias`: Layer biases
- `gnns.n.weight_linear.weight`/`bias`: Linear transformation parameters
- `gnns.n.edge_encoder.weight`/`bias`: Edge feature encoding parameters
- `gnns.n.input_node_embeddings.weight`: Node embedding parameters (for input layer)

Sources: [bio/model_architecture/gat_masking.pth](), [bio/model_architecture/gat_supervised_masking.pth]()

## Loading and Using Pre-trained Models

The pre-trained models can be loaded and fine-tuned using the provided scripts. The following diagram illustrates the workflow:

```mermaid
flowchart LR
    subgraph "Pre-trained Model Storage"
        gin["model_gin/*.pth files"]
        other["model_architecture/*.pth files"]
    end
    
    subgraph "Fine-tuning Process"
        load["Load model with --model_file argument"]
        finetune["finetune.py script"]
        results["Trained model on target task"]
    end
    
    gin --> load
    other --> load
    load --> finetune
    finetune --> results
```

### Loading Code Pattern

Pre-trained models are loaded through the `finetune.py` script using the `--model_file` argument which specifies the path to the pre-trained model file:

```
python finetune.py --model_file model_architecture/gat_supervised_masking.pth --gnn_type gat [other arguments]
```

Internally, the script uses a `from_pretrained()` method to load the model weights and apply them to the appropriate GNN architecture.

Sources: [bio/finetune_tune.sh:6-13](), [bio/finetune_tune.sh:16-17](), [bio/finetune_tune.sh:24-27]()

## Fine-tuning Pre-trained Models

The repository provides a streamlined workflow for fine-tuning pre-trained models on biological datasets. The `finetune_tune.sh` script automates this process for multiple model types and pre-training strategies.

```mermaid
flowchart TD
    subgraph "Pre-trained Models"
        gin["GIN Models in model_gin/"]
        other["Other GNN Models in model_architecture/"]
    end
    
    subgraph "Fine-tuning Configuration"
        script["finetune_tune.sh script"]
        args["Command Line Arguments:
        --model_file: Path to pre-trained model
        --split: Data split strategy
        --gnn_type: GNN architecture
        --epochs: Number of training epochs
        --device: Computing device
        --runseed: Random seed"]
    end
    
    subgraph "Fine-tuning Runtime"
        py["finetune.py script"]
        train["Training Loop"]
        eval["Evaluation"]
    end
    
    gin --> script
    other --> script
    script --> args
    args --> py
    py --> train
    train --> eval
```

### Example Fine-tuning Commands

#### Fine-tuning GIN Models with Different Pre-training Strategies:

- For unsupervised pre-trained models:
  ```
  python finetune.py --model_file model_gin/contextpred.pth --split species --filename gin_contextpred --epochs 50 --device 0 --runseed 0 --gnn_type gin
  ```

- For supervised pre-trained models:
  ```
  python finetune.py --model_file model_gin/supervised_masking.pth --split species --filename gin_supervised_masking --epochs 50 --device 0 --runseed 0 --gnn_type gin
  ```

#### Fine-tuning Other GNN Architectures:

```
python finetune.py --model_file model_architecture/gat_supervised_masking.pth --split species --filename gat_supervised_masking --epochs 50 --device 0 --runseed 0 --gnn_type gat
```

Sources: [bio/finetune_tune.sh:6-28]()

## Available Pre-trained Models

The repository includes the following pre-trained models for biological applications:

### GIN Models (in model_gin/ directory)
- **Unsupervised Pre-training**:
  - `contextpred.pth`: Context prediction pre-training
  - `masking.pth`: Masking pre-training
  - `edgepred.pth`: Edge prediction pre-training
  - `infomax.pth`: Deep Graph InfoMax pre-training
- **Supervised Pre-training**:
  - `supervised.pth`: Supervised pre-training only
  - `supervised_contextpred.pth`: Combined supervised and context prediction
  - `supervised_masking.pth`: Combined supervised and masking
  - `supervised_edgepred.pth`: Combined supervised and edge prediction
  - `supervised_infomax.pth`: Combined supervised and Deep Graph InfoMax

### Other GNN Architectures (in model_architecture/ directory)
- **GCN Model**:
  - `gcn_supervised_masking.pth`: GCN with supervised masking pre-training
- **GAT Model**:
  - `gat_supervised_masking.pth`: GAT with supervised masking pre-training
- **GraphSAGE Model**:
  - `graphsage_supervised_masking.pth`: GraphSAGE with supervised masking pre-training

Sources: [bio/finetune_tune.sh:6-28](), [bio/model_architecture/gat_masking.pth](), [bio/model_architecture/gat_supervised_masking.pth]()

## Integration with the Biological Module

The pre-trained models are a central component of the biological module, bridging the gap between data processing and downstream applications.

```mermaid
graph TD
    subgraph "Data Processing"
        data["Biological Graph Data"]
        batch["Batch Processing"]
        dataloader["Data Loaders"]
    end
    
    subgraph "Pre-trained Models"
        pretrained["Pre-trained GNN Models:
        - GIN Models
        - GCN Models
        - GAT Models
        - GraphSAGE Models"]
    end
    
    subgraph "Fine-tuning and Application"
        ft["finetune.py Script"]
        eval["Performance Evaluation"]
        downstream["Downstream Applications"]
    end
    
    data --> batch
    batch --> dataloader
    dataloader --> ft
    pretrained --> ft
    ft --> eval
    eval --> downstream
```

Sources: [bio/finetune_tune.sh:1-28]()

## Model Selection Guide

When choosing which pre-trained model to use for your biological task, consider the following factors:

| Model Architecture | Strengths | Ideal Applications | Pre-training Strategy Recommendation |
|-------------------|-----------|-------------------|-------------------------------------|
| GIN | Strong structural representation | Molecular property prediction | Try masking or contextpred first |
| GCN | Efficient message passing | Protein-protein interaction networks | supervised_masking recommended |
| GAT | Attention to important interactions | Tasks with varying edge importance | supervised_masking works well |
| GraphSAGE | Handles large graphs efficiently | Large biological networks | supervised_masking is a good start |

For most biological applications, the supervised pre-training models usually perform better than purely unsupervised approaches. If your task involves a specific molecule or protein family, fine-tuning the pre-trained models on a subset of related data before applying to your specific task may improve results.

Sources: [bio/finetune_tune.sh:1-28](), [bio/model_architecture/gat_masking.pth](), [bio/model_architecture/gat_supervised_masking.pth]()

---

# Page: Usage Guide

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

# Page: System Architecture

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