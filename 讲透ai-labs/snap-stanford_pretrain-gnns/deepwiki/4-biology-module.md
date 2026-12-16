<!-- source: DeepWiki mcp.deepwiki.com · repo snap-stanford/pretrain-gnns · page 4 Biology Module · fetched 2026-11-19 -->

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

