<!-- source: DeepWiki mcp.deepwiki.com · repo snap-stanford/pretrain-gnns · page 2 Pre-training Strategies · fetched 2026-11-19 -->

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

