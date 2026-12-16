<!-- source: DeepWiki mcp.deepwiki.com · repo snap-stanford/GraphGym · page 3 GNN Architecture · fetched 2026-11-19 -->

# GNN Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [graphgym/model_builder.py](graphgym/model_builder.py)
- [graphgym/models/gnn.py](graphgym/models/gnn.py)

</details>



This page provides a comprehensive overview of GraphGym's approach to building graph neural networks (GNNs). It covers the fundamental components, architectural patterns, and design principles used in GraphGym's GNN implementation. For information about configuring GNN models, see [Configuration System](#2), and for details about specific layer types, see [Layer Types](#3.2).

## 1. Architectural Overview

GraphGym implements a highly modular and configurable GNN architecture that follows a multi-level hierarchical design. The architecture is organized into the following key components, from simplest to most complex:

1. **Layers**: Individual graph neural network layers
2. **Blocks**: Collections of layers with skip connections
3. **Stages**: Higher-level structures composed of multiple layers or blocks
4. **Model**: Complete GNN models with preprocessing, message passing, and prediction components

```mermaid
flowchart TD
    subgraph "GNN Model Structure"
        A["GNN"]
        B["Preprocess"]
        C["Pre-MP Layers"]
        D["Message Passing Stage"]
        E["Post-MP Head"]
        
        A --> B
        A --> C
        A --> D
        A --> E
        
        subgraph "Stage Types"
            F["GNNStackStage"]
            G["GNNSkipStage"]
        end
        
        D --> F
        D --> G
        
        subgraph "Block Types"
            H["GNNSkipBlock"]
        end
        
        G --> H
        
        subgraph "Layer Types"
            I["GNNLayer"]
        end
        
        F --> I
        H --> I
    end
```

Sources: [graphgym/models/gnn.py:18-183](), [graphgym/model_builder.py:7-10]()

## 2. Model Building Process

Models in GraphGym are created through the `create_model` function, which uses the configuration system to determine which components to include and how to connect them.

```mermaid
sequenceDiagram
    participant User
    participant create_model as "create_model()"
    participant network_dict as "network_dict"
    participant GNN as "GNN Class"
    participant Layers as "GNN Layers"
    
    User->>create_model: Call with dim_in, dim_out
    create_model->>network_dict: Look up model type
    network_dict-->>create_model: Return GNN class
    create_model->>GNN: Instantiate(dim_in, dim_out)
    GNN->>GNN: Initialize node/edge encoders
    GNN->>GNN: Create preprocess module
    GNN->>GNN: Create pre_mp layers
    GNN->>GNN: Create mp stage
    GNN->>GNN: Create post_mp head
    GNN->>GNN: Apply weight initialization
    GNN-->>create_model: Return initialized model
    create_model-->>User: Return complete model
```

Sources: [graphgym/model_builder.py:13-31]()

## 3. GNN Class Structure

The core of GraphGym's GNN architecture is the `GNN` class, which serves as the main model class for graph neural networks.

```mermaid
classDiagram
    class GNN {
        +preprocess: Preprocess
        +pre_mp: GNNPreMP (optional)
        +mp: GNNStage
        +post_mp: GNNHead
        +node_encoder: NodeEncoder (optional)
        +edge_encoder: EdgeEncoder (optional)
        +forward(batch)
    }
    
    class GNNStage {
        <<interface>>
        +forward(batch)
    }
    
    class GNNStackStage {
        +dim_out: int
        +forward(batch)
    }
    
    class GNNSkipStage {
        +dim_out: int
        +forward(batch)
    }
    
    class GNNSkipBlock {
        +f: nn.Sequential
        +act: activation function
        +forward(batch)
    }
    
    class GNNLayer {
        +forward(batch)
    }
    
    GNN o-- GNNStage
    GNNStage <|-- GNNStackStage
    GNNStage <|-- GNNSkipStage
    GNNSkipStage o-- GNNSkipBlock
    GNNSkipBlock o-- GNNLayer
    GNNStackStage o-- GNNLayer
```

Sources: [graphgym/models/gnn.py:139-183](), [graphgym/models/gnn.py:84-99](), [graphgym/models/gnn.py:102-126](), [graphgym/models/gnn.py:50-80](), [graphgym/models/gnn.py:18-28]()

## 4. GNN Components in Detail

### 4.1 GNN Layer

`GNNLayer` is a wrapper function that creates a generalized GNN layer. It uses the configuration to determine the specific layer type.

```
dim_in (int) → GNNLayer → dim_out (int)
```

Key aspects:
- Configurable layer type via `cfg.gnn.layer_type`
- Optional activation function
- Implemented using `GeneralLayer` which handles various layer types

Sources: [graphgym/models/gnn.py:18-28]()

### 4.2 Pre-Message Passing Layers

The `GNNPreMP` function creates a multi-layer neural network applied before message passing.

```
dim_in (int) → Linear → [Linear → ...]* → dim_out (int)
```

Key aspects:
- Uses `GeneralMultiLayer` to create a sequence of linear layers
- Configured via `cfg.gnn.layers_pre_mp` (number of layers)
- Typically used to transform node features before message passing

Sources: [graphgym/models/gnn.py:31-46]()

### 4.3 GNN Stages

GraphGym implements two main types of GNN stages:

1. **Stack Stage (`GNNStackStage`)**: A simple stage that sequentially applies GNN layers

```
Input → GNNLayer → GNNLayer → ... → GNNLayer → Output
```

2. **Skip Stage (`GNNSkipStage`)**: A stage with skip connections between blocks of layers

```
Input → GNNSkipBlock → GNNSkipBlock → ... → GNNSkipBlock → Output
```

The skip stage type is further specified by `cfg.gnn.stage_type`:
- `skipsum`: Skip connections use element-wise addition
- `skipconcat`: Skip connections use feature concatenation

Sources: [graphgym/models/gnn.py:84-99](), [graphgym/models/gnn.py:102-126]()

### 4.4 GNN Skip Blocks

`GNNSkipBlock` implements a residual/skip connection block for GNNs.

```mermaid
flowchart LR
    A["Input"] --> B["GNNLayers"]
    A --> D{{"Operation"}}
    B --> D
    D --> E["Activation"]
    E --> F["Output"]
    
    subgraph "Skip Connection"
        D
    end
    
    subgraph "GNNLayers"
        B
    end
```

Key aspects:
- Supports two types of skip connections:
  - `skipsum`: Sum the input with the layer output (requires same dimensions)
  - `skipconcat`: Concatenate the input with the layer output
- Applies activation function after skip connection

Sources: [graphgym/models/gnn.py:50-80]()

## 5. Complete GNN Model

The `GNN` class represents a complete GNN model with the following components:

```mermaid
flowchart LR
    A["Input Batch"] --> B["Node/Edge Encoding"]
    B --> C["Preprocess"]
    C --> D["Pre-MP Layers"]
    D --> E["Message Passing"]
    E --> F["Post-MP Head"]
    F --> G["Output"]
    
    subgraph "Optional Components"
        B
        D
    end
    
    subgraph "Core Components"
        C
        E
        F
    end
```

Components in detail:

1. **Node/Edge Encoding**: Optional encoding of integer node/edge features using embeddings
2. **Preprocess**: Feature augmentation and preprocessing
3. **Pre-MP Layers**: Optional feedforward layers before message passing
4. **Message Passing**: Core GNN stage implementing graph message passing
5. **Post-MP Head**: Task-specific prediction head (e.g., for classification, regression)

Sources: [graphgym/models/gnn.py:139-183]()

## 6. Model Building Process

The model building process in GraphGym is implemented in the `create_model` function:

```mermaid
flowchart TD
    A["create_model(dim_in, dim_out)"] --> B{"Get model type\nfrom config"}
    B --> C["Instantiate model\nclass from network_dict"]
    C --> D["Initialize model\ncomponents"]
    D --> E["Transfer model\nto device"]
    E --> F["Return model"]
```

Key aspects:
- Uses a registry pattern with `network_dict` to map model types to implementations
- Handles special cases like binary classification
- Transfers the model to the specified device
- Configurable through the configuration system

Sources: [graphgym/model_builder.py:13-31]()

## 7. Forward Pass

The forward pass in a GNN model follows a simple sequential pattern:

```mermaid
sequenceDiagram
    participant Batch
    participant GNN
    participant NodeEncoder
    participant Preprocess
    participant PreMP
    participant MP
    participant PostMP
    
    Batch->>GNN: forward(batch)
    
    alt Has node encoder
        GNN->>NodeEncoder: forward(batch)
        NodeEncoder-->>GNN: Updated batch
    end
    
    GNN->>Preprocess: forward(batch)
    Preprocess-->>GNN: Updated batch
    
    alt Has pre_mp layers
        GNN->>PreMP: forward(batch)
        PreMP-->>GNN: Updated batch
    end
    
    alt Has mp layers
        GNN->>MP: forward(batch)
        MP-->>GNN: Updated batch
    end
    
    GNN->>PostMP: forward(batch)
    PostMP-->>GNN: Updated batch
    
    GNN-->>Batch: Return updated batch
```

Key aspects:
- Each module in the GNN sequentially processes the batch
- The batch object contains node features, edge features, and other graph data
- Each module updates the batch and passes it to the next module

Sources: [graphgym/models/gnn.py:180-183]()

## 8. Integration with Configuration System

The GNN architecture is highly configurable through GraphGym's configuration system. Key configuration options include:

| Configuration | Description | Impact on GNN Architecture |
|---------------|-------------|----------------------------|
| `cfg.gnn.layer_type` | Type of GNN layer to use | Determines the message passing mechanism |
| `cfg.gnn.layers_pre_mp` | Number of layers before message passing | Controls feature transformation before MP |
| `cfg.gnn.layers_mp` | Number of message passing layers | Depth of the GNN |
| `cfg.gnn.dim_inner` | Inner dimension of GNN layers | Width of the GNN |
| `cfg.gnn.stage_type` | Type of GNN stage | Controls layer connectivity (stack vs. skip) |
| `cfg.gnn.skip_every` | Number of layers in each skip block | Frequency of skip connections |
| `cfg.dataset.task` | Task type | Determines the head component |
| `cfg.dataset.node_encoder` | Whether to use node encoding | Controls feature preprocessing |
| `cfg.dataset.edge_encoder` | Whether to use edge encoding | Controls edge feature preprocessing |

Sources: [graphgym/models/gnn.py:18-28](), [graphgym/models/gnn.py:84-99](), [graphgym/models/gnn.py:102-126](), [graphgym/models/gnn.py:139-183]()

## Summary

GraphGym's GNN architecture provides a flexible and modular framework for building graph neural networks. The architecture follows a hierarchical design with layers, blocks, stages, and complete models. This design allows for easy experimentation with different GNN architectures by configuring the various components through the configuration system.

The architecture supports various GNN design patterns, including:
1. Layer stacking
2. Skip connections (both sum and concatenation-based)
3. Feature preprocessing and transformation
4. Task-specific heads

This flexibility makes GraphGym an ideal platform for researching and developing new GNN architectures.

---

