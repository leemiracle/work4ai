<!-- source: DeepWiki mcp.deepwiki.com · repo snap-stanford/GraphGym · page 4 Data Pipeline · fetched 2026-11-19 -->

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphgym/loader.py](graphgym/loader.py)

</details>



This document provides a comprehensive overview of GraphGym's data pipeline, which handles the loading, transformation, and preparation of graph datasets for GNN training and evaluation. The data pipeline is a crucial component that bridges raw graph data and the training process.

For information about the training process itself, see [Training and Evaluation](#5). For details about specific dataset loading mechanisms, see [Dataset Loading](#4.1).

## Overview

GraphGym's data pipeline follows a well-defined sequence of steps that prepare graph data for GNN training:

1. **Dataset Loading**: Load graph datasets from various sources and formats
2. **Pre-split Transformation**: Apply transformations to the entire dataset
3. **Dataset Splitting**: Divide the dataset into train/validation/test sets
4. **Post-split Transformation**: Apply transformations to each split separately
5. **DataLoader Creation**: Create efficient data loaders for training

The diagram below illustrates the high-level data pipeline workflow:

```mermaid
flowchart TB
    subgraph "GraphGym Data Pipeline"
        A["load_dataset()"] --> B["filter_graphs()"]
        B --> C["create_dataset()"]
        C --> D["transform_before_split()"]
        D --> E["Dataset Split"]
        E --> F["transform_after_split()"]
        F --> G["create_loader()"]
        G --> H["DataLoaders for Training"]
    end
```

Sources: [graphgym/loader.py:93-124, 217-270, 273-291]()

## Dataset Loading

GraphGym supports multiple data formats and sources, allowing researchers to work with a wide variety of graph datasets.

### Supported Data Formats

The data pipeline can load graphs from these primary formats:

- **PyG Format**: PyTorch Geometric datasets (TUDataset, Planetoid, etc.)
- **NetworkX Format**: Graphs stored as `.pkl` or `.gpickle` files
- **OGB Format**: Open Graph Benchmark datasets
- **Custom Formats**: User-defined data loaders through the registration system

### Loading Process

The main entry point for dataset loading is the `load_dataset()` function, which delegates to format-specific loading functions:

```mermaid
flowchart TD
    A["load_dataset()"] --> B{Registered Custom Loader?}
    B -->|Yes| C["Call Custom Loader"]
    B -->|No| D{Format Type?}
    D -->|PyG| E["load_pyg()"]
    D -->|NetworkX| F["load_nx()"]
    D -->|OGB| G["PygGraphPropPredDataset"]
    
    E --> H["GraphDataset.pyg_to_graphs()"]
    F --> I["Read from .pkl/.gpickle"]
    G --> J["GraphDataset.pyg_to_graphs()"]
    
    C --> K["List of Graphs"]
    H --> K
    I --> K
    J --> K
```

Sources: [graphgym/loader.py:23-124]()

## Data Transformation

GraphGym applies transformations to datasets at two different stages: before and after splitting the dataset into train/validation/test sets.

### Pre-split Transformations

Transformations applied to the entire dataset before splitting:

1. **Feature Removal**: Optionally remove node features
2. **Feature Augmentation**: Add synthetic node/edge/graph features
3. **Label Augmentation**: Replace or augment labels
4. **Path Length Calculation**: For ID-GNN path prediction tasks

The `transform_before_split()` function orchestrates these transformations:

```mermaid
flowchart LR
    A["Dataset"] --> B["transform_before_split()"]
    B --> C{Remove Features?}
    C -->|Yes| D["remove_node_feature"]
    C -->|No| E["Feature Augmentation"]
    D --> E
    E --> F{Augment Label?}
    F -->|Yes| G["_replace_label"]
    F -->|No| H["Path Length Calculation (ID-GNN)"]
    G --> H
    H --> I["Transformed Dataset"]
```

Sources: [graphgym/loader.py:139-167]()

### Post-split Transformations

Transformations applied to each train/validation/test split separately:

1. **Ego-net Transformation**: Convert graphs to ego-networks
2. **Edge-net Transformation**: Convert graphs to edge-networks

These transformations are applied based on configuration settings in `transform_after_split()`:

```mermaid
flowchart TD
    A["Split Datasets"] --> B["transform_after_split()"]
    B --> C{Transform Type?}
    C -->|"ego"| D["ego_nets Transform"]
    C -->|"edge"| E["edge_nets Transform"]
    C -->|None| F["No Transform"]
    D --> G["Transformed Split Datasets"]
    E --> G
    F --> G
```

Sources: [graphgym/loader.py:170-189]()

## Dataset Preparation

The dataset preparation process involves filtering, creating the dataset object, and splitting it into training, validation, and test sets.

### Filtering Graphs

GraphGym can filter graphs based on a minimum number of nodes, which is determined by the task type:

```
For node/edge tasks: Minimum 5 nodes
For graph tasks: No minimum requirement
```

Sources: [graphgym/loader.py:127-136]()

### Dataset Creation

The DeepSnap `GraphDataset` class is used to create a unified dataset representation from the loaded graphs. This handles task-specific configurations such as edge sampling for link prediction:

```mermaid
classDiagram
    class GraphDataset {
        +graphs: List[Graph]
        +task: String
        +edge_train_mode: String
        +edge_message_ratio: Float
        +edge_negative_sampling_ratio: Float
        +resample_disjoint: Bool
        +minimum_node_per_graph: Int
    }
```

Sources: [graphgym/loader.py:217-237]()

### Dataset Splitting

GraphGym supports two approaches for splitting datasets:

1. **Custom Splits**: For OGB datasets, using predefined splits
2. **Random Splits**: For other datasets, using DeepSnap's split functionality

```mermaid
flowchart TD
    A["Dataset"] --> B{Dataset Format?}
    B -->|OGB| C["Use OGB Custom Splits"]
    B -->|Other| D["Random Split with DeepSnap"]
    C --> E["Train/Val/Test Datasets"]
    D --> E
    E --> F["set_dataset_info()"]
    F --> G["Configure dim_in, dim_out, num_splits"]
```

Sources: [graphgym/loader.py:243-262]()

## Data Loaders

The final step in the data pipeline is creating PyTorch DataLoaders for efficiently loading and batching graphs during training.

### DataLoader Creation

The `create_loader()` function creates DataLoaders for each dataset split:

- **Training loader**: Configured with shuffling enabled
- **Validation/Test loaders**: Configured with shuffling disabled

Each DataLoader uses DeepSnap's `Batch.collate()` function to properly batch graph data:

```mermaid
flowchart LR
    A["Split Datasets"] --> B["create_loader()"]
    B --> C["Training DataLoader"]
    B --> D["Validation DataLoader"]
    B --> E["Test DataLoader"]
    C --> F["Batch.collate()"]
    D --> F
    E --> F
    F --> G["Batched Graphs for Training"]
```

Sources: [graphgym/loader.py:273-291]()

## Complete Data Pipeline Flow

The entire data pipeline is orchestrated by the `create_dataset()` function, which calls the other components in sequence. Here's the complete flow:

```mermaid
sequenceDiagram
    participant ML as Main Logic
    participant LD as load_dataset()
    participant FG as filter_graphs()
    participant GD as GraphDataset
    participant TB as transform_before_split()
    participant DS as Dataset Split
    participant TA as transform_after_split()
    participant CL as create_loader()
    
    ML->>LD: Call load_dataset()
    LD-->>ML: Return raw graphs
    ML->>FG: Call filter_graphs()
    FG-->>ML: Return min_node requirement
    ML->>GD: Create GraphDataset
    GD-->>ML: Return dataset
    ML->>TB: Apply pre-split transforms
    TB-->>ML: Return transformed dataset
    ML->>DS: Split dataset
    DS-->>ML: Return split datasets
    ML->>TA: Apply post-split transforms
    TA-->>ML: Return transformed splits
    ML->>CL: Create data loaders
    CL-->>ML: Return train/val/test loaders
```

Sources: [graphgym/loader.py:217-291]()

## Configuration Options

The data pipeline is highly configurable through GraphGym's configuration system. Key configuration options include:

| Configuration | Description |
|---------------|-------------|
| `cfg.dataset.format` | Data format (PyG, nx, OGB) |
| `cfg.dataset.name` | Dataset name |
| `cfg.dataset.dir` | Dataset directory |
| `cfg.dataset.task` | Task type (node, edge, graph) |
| `cfg.dataset.transductive` | Transductive or inductive setting |
| `cfg.dataset.split` | Train/val/test split ratio |
| `cfg.dataset.transform` | Transform type (ego, edge) |
| `cfg.dataset.edge_train_mode` | Edge training mode for link prediction |
| `cfg.dataset.edge_message_ratio` | Ratio of edges for message passing |
| `cfg.dataset.edge_negative_sampling_ratio` | Ratio for negative edge sampling |
| `cfg.train.batch_size` | Batch size for data loading |

Sources: [graphgym/loader.py:97-104, 230-236, 252-254, 274-290]()

## Extension Points

GraphGym's data pipeline provides several extension points for customization:

1. **Custom Data Loaders**: Register custom data loading functions
2. **Feature Augmentation**: Define custom feature augmentation logic
3. **Custom Transformations**: Implement custom graph transformations

For details on extending these components, see [Extension and Customization](#7).

Sources: [graphgym/loader.py:102-106]()

---

