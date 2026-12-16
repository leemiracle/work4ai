<!-- source: DeepWiki mcp.deepwiki.com · repo dmlc/dgl · page 5 Neural Network Modules · fetched 2026-11-19 -->

# Neural Network Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_templates/classtemplate.rst](docs/source/_templates/classtemplate.rst)
- [docs/source/api/python/nn-pytorch.rst](docs/source/api/python/nn-pytorch.rst)
- [python/dgl/nn/pytorch/__init__.py](python/dgl/nn/pytorch/__init__.py)
- [python/dgl/nn/pytorch/conv/__init__.py](python/dgl/nn/pytorch/conv/__init__.py)
- [python/dgl/nn/pytorch/conv/gineconv.py](python/dgl/nn/pytorch/conv/gineconv.py)
- [python/dgl/nn/pytorch/explain/__init__.py](python/dgl/nn/pytorch/explain/__init__.py)
- [python/dgl/nn/pytorch/explain/pgexplainer.py](python/dgl/nn/pytorch/explain/pgexplainer.py)
- [python/dgl/nn/pytorch/explain/subgraphx.py](python/dgl/nn/pytorch/explain/subgraphx.py)
- [python/dgl/nn/pytorch/gt/__init__.py](python/dgl/nn/pytorch/gt/__init__.py)
- [python/dgl/nn/pytorch/gt/biased_mha.py](python/dgl/nn/pytorch/gt/biased_mha.py)
- [python/dgl/nn/pytorch/gt/degree_encoder.py](python/dgl/nn/pytorch/gt/degree_encoder.py)
- [python/dgl/nn/pytorch/gt/egt.py](python/dgl/nn/pytorch/gt/egt.py)
- [python/dgl/nn/pytorch/gt/graphormer.py](python/dgl/nn/pytorch/gt/graphormer.py)
- [python/dgl/nn/pytorch/gt/lap_pos_encoder.py](python/dgl/nn/pytorch/gt/lap_pos_encoder.py)
- [python/dgl/nn/pytorch/gt/path_encoder.py](python/dgl/nn/pytorch/gt/path_encoder.py)
- [python/dgl/nn/pytorch/gt/spatial_encoder.py](python/dgl/nn/pytorch/gt/spatial_encoder.py)
- [python/dgl/nn/pytorch/utils.py](python/dgl/nn/pytorch/utils.py)
- [tests/python/pytorch/nn/test_nn.py](tests/python/pytorch/nn/test_nn.py)
- [tests/utils/graph_cases.py](tests/utils/graph_cases.py)

</details>



This document provides a comprehensive overview of the neural network modules in the Deep Graph Library (DGL). These modules form the core building blocks for implementing Graph Neural Networks (GNNs) and other graph-based deep learning models. They are designed to be compatible with the PyTorch deep learning framework, with some modules also available for MXNet and TensorFlow.

For information about the overall DGL architecture, see [Architecture Overview](#1.2). For details on GraphBolt's data loading and sampling capabilities, see [GraphBolt](#3).

## Module Architecture

The neural network modules in DGL follow a modular and extensible design pattern. They implement various graph neural network operations that can be composed to build complex graph-based models.

```mermaid
graph TD
    subgraph "DGL Neural Network Modules"
        Conv["Graph Convolution Layers<br>- GraphConv<br>- GATConv<br>- SAGEConv<br>- RelGraphConv<br>..."]
        Pool["Global Pooling Layers<br>- SumPooling<br>- AvgPooling<br>- GlobalAttentionPooling<br>..."]
        Hetero["Heterogeneous Modules<br>- HeteroGraphConv<br>- HeteroLinear<br>- HeteroEmbedding<br>..."]
        GT["Graph Transformers<br>- GraphormerLayer<br>- EGTLayer<br>- SpatialEncoder<br>..."]
        Utility["Utility Modules<br>- Sequential<br>- WeightBasis<br>- JumpingKnowledge<br>..."]
        Explain["Explainers<br>- GNNExplainer<br>- SubgraphX<br>- PGExplainer<br>..."]
        Link["Link Prediction<br>- EdgePredictor<br>- TransE<br>- TransR<br>..."]
        NetEmb["Network Embedding<br>- DeepWalk<br>- MetaPath2Vec<br>..."]
    end

    subgraph "DGL Core Components"
        DGLGraph["DGLGraph<br>(Graph Data Structure)"]
        GraphOps["Graph Operations"]
    end

    subgraph "Backend Framework"
        PyTorch["PyTorch"]
        MXNet["MXNet"]
        TensorFlow["TensorFlow"]
    end

    Conv --> DGLGraph
    Pool --> DGLGraph
    Hetero --> DGLGraph
    Conv --> GraphOps
    Pool --> GraphOps
    Hetero --> GraphOps
    
    DGLGraph --> PyTorch
    GraphOps --> PyTorch
    DGLGraph --> MXNet
    GraphOps --> MXNet
    DGLGraph --> TensorFlow
    GraphOps --> TensorFlow
```

Sources: [docs/source/api/python/nn-pytorch.rst:1-163](). [python/dgl/nn/pytorch/__init__.py:1-14]().

## Graph Convolution Layers

Graph convolution layers form the core of graph neural networks. They define how information is exchanged between nodes in a graph through message passing. DGL implements a wide variety of GNN layers that operate through different message passing schemes.

```mermaid
classDiagram
    class MessagePassing {
        message()
        aggregate()
        update()
    }
    
    class BaseConv {
        forward(graph, feat)
    }
    
    MessagePassing <|-- BaseConv
    
    BaseConv <|-- GraphConv
    BaseConv <|-- GATConv
    BaseConv <|-- GATv2Conv
    BaseConv <|-- SAGEConv
    BaseConv <|-- RelGraphConv
    BaseConv <|-- GINConv
    BaseConv <|-- GINEConv
    BaseConv <|-- ChebConv
    BaseConv <|-- SGConv
    BaseConv <|-- APPNPConv
    
    class GraphConv {
        weight
        bias
        norm
        forward(graph, feat)
    }
    
    class GATConv {
        heads
        feat_drop
        attn_drop
        forward(graph, feat)
    }
    
    class SAGEConv {
        aggregator_type
        feat_drop
        forward(graph, feat)
    }
    
    class RelGraphConv {
        num_rels
        regularizer
        forward(graph, feat, etype)
    }
    
    class GINConv {
        apply_func
        aggregator_type
        init_eps
        forward(graph, feat)
    }
    
    class GINEConv {
        apply_func
        init_eps
        forward(graph, node_feat, edge_feat)
    }
```

Sources: [python/dgl/nn/pytorch/conv/__init__.py:1-78](). [tests/python/pytorch/nn/test_nn.py:51-220]().

### Principal Convolution Layers

Here's a summary of the key graph convolution layers:

| Layer | Description | Key Features |
|-------|-------------|--------------|
| `GraphConv` | Basic graph convolution layer | Supports different normalization methods |
| `GATConv` | Graph Attention Network | Multi-head attention mechanism |
| `SAGEConv` | GraphSAGE convolution | Multiple aggregation types (mean, pool, LSTM) |
| `RelGraphConv` | Relational graph convolution | Handles multiple relation types |
| `GINConv` | Graph Isomorphism Network | Supports different aggregation functions |
| `GINEConv` | GIN with edge features | Incorporates edge features in message passing |
| `ChebConv` | Chebyshev spectral convolution | Spectral-based graph convolutions |
| `EdgeConv` | Dynamic Edge Convolution | For point clouds and geometric learning |
| `TAGConv` | Topology Adaptive Graph conv | Utilizes powers of graph adjacency matrix |

Sources: [python/dgl/nn/pytorch/conv/__init__.py:1-78](). [python/dgl/nn/pytorch/conv/gineconv.py:1-97]().

## Global Pooling Layers

Global pooling layers aggregate node-level features to graph-level representations, which is essential for graph classification tasks.

```mermaid
flowchart TD
    subgraph "Graph"
        N1["Node 1<br>Feature"]
        N2["Node 2<br>Feature"]
        N3["Node 3<br>Feature"]
        N4["Node 4<br>Feature"]
    end
    
    subgraph "Pooling Operations"
        Sum["SumPooling<br>h_G = sum(h_i)"]
        Mean["AvgPooling<br>h_G = mean(h_i)"]
        Max["MaxPooling<br>h_G = max(h_i)"]
        Attention["GlobalAttentionPooling<br>h_G = sum(a_i * h_i)"]
        Sort["SortPooling<br>h_G = sort_and_concatenate(h_i)"]
    end
    
    subgraph "Graph-Level Output"
        GraphRepr["Graph Representation"]
    end
    
    N1 --> Sum
    N2 --> Sum
    N3 --> Sum
    N4 --> Sum
    
    N1 --> Mean
    N2 --> Mean
    N3 --> Mean
    N4 --> Mean
    
    N1 --> Max
    N2 --> Max
    N3 --> Max
    N4 --> Max
    
    N1 --> Attention
    N2 --> Attention
    N3 --> Attention
    N4 --> Attention
    
    N1 --> Sort
    N2 --> Sort
    N3 --> Sort
    N4 --> Sort
    
    Sum --> GraphRepr
    Mean --> GraphRepr
    Max --> GraphRepr
    Attention --> GraphRepr
    Sort --> GraphRepr
```

Sources: [docs/source/api/python/nn-pytorch.rst:70-86](). [tests/python/pytorch/nn/test_nn.py:321-390]().

The main pooling layers in DGL include:

| Layer | Description | Use Case |
|-------|-------------|----------|
| `SumPooling` | Sums node features | Simple aggregation |
| `AvgPooling` | Averages node features | When all nodes contribute equally |
| `MaxPooling` | Takes maximum across node features | When capturing the most salient features |
| `GlobalAttentionPooling` | Weighted sum using attention | When some nodes are more important than others |
| `SortPooling` | Sorts nodes and concatenates features | When node ordering matters |
| `Set2Set` | Set-to-set pooling with LSTM | For permutation invariant reading |
| `SetTransformer` | Set transformer for permutation invariance | Advanced permutation invariant aggregation |

Sources: [docs/source/api/python/nn-pytorch.rst:70-86](). [tests/python/pytorch/nn/test_nn.py:276-426]().

## Heterogeneous Learning Modules

DGL provides specialized modules for heterogeneous graphs that contain multiple types of nodes and edges.

```mermaid
flowchart TD
    subgraph "Heterogeneous Graph"
        User["User Nodes"]
        Item["Item Nodes"]
        Category["Category Nodes"]
        User -- "clicks" --> Item
        User -- "follows" --> User
        Item -- "belongs_to" --> Category
    end

    subgraph "Heterogeneous NN Modules"
        HeteroGraphConv["HeteroGraphConv<br>- Relation-specific convolutions"]
        HeteroLinear["HeteroLinear<br>- Type-specific linear transformation"]
        HeteroEmbedding["HeteroEmbedding<br>- Type-specific embeddings"]
        TypedLinear["TypedLinear<br>- Relation-type-specific transformation"]
    end

    subgraph "Output"
        NodeRepr["Node Representations"]
    end

    User --> HeteroGraphConv
    Item --> HeteroGraphConv
    Category --> HeteroGraphConv
    
    HeteroGraphConv --> HeteroLinear
    HeteroLinear --> NodeRepr
    
    User --> HeteroEmbedding
    Item --> HeteroEmbedding
    Category --> HeteroEmbedding
    
    HeteroEmbedding --> TypedLinear
    TypedLinear --> NodeRepr
```

Sources: [docs/source/api/python/nn-pytorch.rst:100-111]().

The key heterogeneous modules include:

| Module | Description | Usage |
|--------|-------------|-------|
| `HeteroGraphConv` | Applies different convolutions for different relation types | Multi-relation message passing |
| `HeteroLinear` | Type-specific linear transformations | When different node types need different projections |
| `HeteroEmbedding` | Type-specific embedding layers | For embedding different node types |
| `TypedLinear` | Relation-type-specific linear transformations | For handling different relation types |

Sources: [docs/source/api/python/nn-pytorch.rst:100-111]().

## Graph Transformer Modules

DGL implements graph transformer modules that combine the power of transformers with graph structures.

```mermaid
flowchart TD
    subgraph "Input Graph"
        Nodes["Node Features"]
        Edges["Edge Features"]
        Structure["Graph Structure"]
    end
    
    subgraph "Transformer Encodings"
        DegreeEnc["DegreeEncoder<br>- Encodes node degree"]
        LapPosEnc["LapPosEncoder<br>- Laplacian positional encoding"]
        PathEnc["PathEncoder<br>- Path-based encoding"]
        SpatialEnc["SpatialEncoder<br>- Distance-based encoding"]
    end
    
    subgraph "Graph Transformer Layers"
        BiasedMHA["BiasedMHA<br>- Biased multi-head attention"]
        Graphormer["GraphormerLayer<br>- Graph transformer layer"]
        EGT["EGTLayer<br>- Edge-augmented transformer"]
    end
    
    subgraph "Output"
        NodeOutput["Node Representations"]
        EdgeOutput["Edge Representations"]
    end
    
    Nodes --> DegreeEnc
    Structure --> LapPosEnc
    Structure --> PathEnc
    Structure --> SpatialEnc
    
    DegreeEnc --> BiasedMHA
    LapPosEnc --> BiasedMHA
    PathEnc --> BiasedMHA
    SpatialEnc --> BiasedMHA
    
    BiasedMHA --> Graphormer
    BiasedMHA --> EGT
    Edges --> EGT
    
    Graphormer --> NodeOutput
    EGT --> NodeOutput
    EGT --> EdgeOutput
```

Sources: [docs/source/api/python/nn-pytorch.rst:148-162](). [python/dgl/nn/pytorch/gt/graphormer.py:1-128](). [python/dgl/nn/pytorch/gt/egt.py:1-177]().

Key Graph Transformer components:

| Component | Description | Function |
|-----------|-------------|----------|
| `DegreeEncoder` | Encodes node degrees | Provides structural information based on node connectivity |
| `LapPosEncoder` | Laplacian positional encoder | Encodes graph structure using Laplacian eigenvectors |
| `PathEncoder` | Path-based encoder | Encodes shortest paths between node pairs |
| `SpatialEncoder` | Spatial encoder | Encodes distances between nodes |
| `BiasedMHA` | Biased multi-head attention | Attention module that incorporates graph bias |
| `GraphormerLayer` | Graph transformer layer | Complete transformer layer for graphs |
| `EGTLayer` | Edge-augmented transformer layer | Transformer that also updates edge features |

Sources: [docs/source/api/python/nn-pytorch.rst:148-162](). [python/dgl/nn/pytorch/gt/spatial_encoder.py:1-209](). [python/dgl/nn/pytorch/gt/lap_pos_encoder.py:1-162](). [python/dgl/nn/pytorch/gt/path_encoder.py:1-86](). [python/dgl/nn/pytorch/gt/degree_encoder.py:1-98](). [python/dgl/nn/pytorch/gt/biased_mha.py:1-158]().

## Explanation Modules

DGL includes several modules for explaining predictions made by graph neural networks.

```mermaid
flowchart TD
    subgraph "GNN Model"
        Model["Trained GNN Model"]
    end
    
    subgraph "Input"
        Graph["Input Graph"]
        Features["Node/Edge Features"]
        Target["Target Prediction"]
    end
    
    subgraph "Explainer Modules"
        GNNExplainer["GNNExplainer<br>- Gradient-based optimization"]
        SubgraphX["SubgraphX<br>- Monte Carlo tree search"]
        PGExplainer["PGExplainer<br>- Parameterized explainer"]
        HeteroExplainer["HeteroGNNExplainer<br>- For heterogeneous graphs"]
    end
    
    subgraph "Output"
        EdgeMask["Important Edges"]
        NodeMask["Important Nodes"]
        Subgraph["Explanatory Subgraph"]
    end
    
    Graph --> GNNExplainer
    Features --> GNNExplainer
    Model --> GNNExplainer
    Target --> GNNExplainer
    
    Graph --> SubgraphX
    Features --> SubgraphX
    Model --> SubgraphX
    Target --> SubgraphX
    
    Graph --> PGExplainer
    Features --> PGExplainer
    Model --> PGExplainer
    Target --> PGExplainer
    
    Graph --> HeteroExplainer
    Features --> HeteroExplainer
    Model --> HeteroExplainer
    Target --> HeteroExplainer
    
    GNNExplainer --> EdgeMask
    GNNExplainer --> NodeMask
    
    SubgraphX --> Subgraph
    
    PGExplainer --> EdgeMask
    
    HeteroExplainer --> EdgeMask
    HeteroExplainer --> NodeMask
```

Sources: [docs/source/api/python/nn-pytorch.rst:115-134](). [python/dgl/nn/pytorch/explain/pgexplainer.py:1-637](). [python/dgl/nn/pytorch/explain/subgraphx.py:1-603](). [python/dgl/nn/pytorch/explain/__init__.py:1-6]().

Key explainer modules:

| Explainer | Description | Approach |
|-----------|-------------|----------|
| `GNNExplainer` | Explains individual predictions | Optimizes edge masks via gradient descent |
| `HeteroGNNExplainer` | Explains heterogeneous GNNs | Extends GNNExplainer for heterogeneous graphs |
| `SubgraphX` | Identifies explanatory subgraphs | Uses Monte Carlo tree search and Shapley values |
| `HeteroSubgraphX` | For heterogeneous graphs | Extends SubgraphX for heterogeneous graphs |
| `PGExplainer` | Parameterized explainer | Learns to generate explanations across samples |
| `HeteroPGExplainer` | For heterogeneous graphs | Extends PGExplainer for heterogeneous graphs |

Sources: [docs/source/api/python/nn-pytorch.rst:115-134](). [python/dgl/nn/pytorch/explain/__init__.py:1-6]().

## Utility Modules

DGL provides various utility modules to facilitate the construction and training of graph neural networks.

```mermaid
flowchart TD
    subgraph "Utility Modules"
        Sequential["Sequential<br>- Stack GNN modules"]
        WeightBasis["WeightBasis<br>- Basis decomposition"]
        JK["JumpingKnowledge<br>- Multi-layer aggregation"]
        LP["LabelPropagation<br>- Semi-supervised learning"]
        LaplacianPE["LaplacianPosEnc<br>- Positional encoding"]
    end
    
    subgraph "GNN Modules"
        Conv["Graph Convolution Layers"]
        Pool["Pooling Layers"]
    end
    
    subgraph "Applications"
        NodeClass["Node Classification"]
        GraphClass["Graph Classification"]
        LinkPred["Link Prediction"]
    end
    
    Conv --> Sequential
    Pool --> Sequential
    
    Sequential --> NodeClass
    Sequential --> GraphClass
    Sequential --> LinkPred
    
    Conv --> JK
    JK --> NodeClass
    
    WeightBasis --> Conv
    LP --> NodeClass
    LaplacianPE --> Conv
```

Sources: [docs/source/api/python/nn-pytorch.rst:113-135](). [python/dgl/nn/pytorch/utils.py:1-557]().

Key utility modules:

| Module | Description | Usage |
|--------|-------------|-------|
| `Sequential` | Container for stacking GNN modules | Creating multi-layer GNNs |
| `WeightBasis` | Basis decomposition for parameters | Regularizing large parameter matrices |
| `JumpingKnowledge` | Aggregating representations across layers | Improving performance of deep GNNs |
| `LabelPropagation` | Label propagation for semi-supervised learning | When labeled data is scarce |
| `NodeEmbedding` | Sparse node embedding layer | For large-scale graphs |
| `KNNGraph` | K-nearest neighbor graph construction | For point clouds or other metric spaces |

Sources: [docs/source/api/python/nn-pytorch.rst:113-135](). [python/dgl/nn/pytorch/utils.py:113-232](). [python/dgl/nn/pytorch/utils.py:235-293](). [python/dgl/nn/pytorch/utils.py:296-422](). [python/dgl/nn/pytorch/utils.py:425-556]().

## Link Prediction and Network Embedding Modules

DGL provides specialized modules for link prediction, knowledge graph completion, and network embedding tasks.

```mermaid
flowchart TD
    subgraph "Link Prediction"
        EdgePred["EdgePredictor<br>- Link prediction scoring"]
        TransE["TransE<br>- Translation-based scoring"]
        TransR["TransR<br>- Relation-specific projection"]
    end
    
    subgraph "Network Embedding"
        DeepWalk["DeepWalk<br>- Random walk based embedding"]
        MetaPath2Vec["MetaPath2Vec<br>- Metapath-guided random walks"]
    end
    
    subgraph "Applications"
        LinkPrediction["Link Prediction Tasks"]
        KGCompletion["Knowledge Graph Completion"]
        NodeClassification["Node Classification"]
    end
    
    EdgePred --> LinkPrediction
    TransE --> KGCompletion
    TransR --> KGCompletion
    
    DeepWalk --> NodeClassification
    DeepWalk --> LinkPrediction
    MetaPath2Vec --> NodeClassification
    MetaPath2Vec --> LinkPrediction
```

Sources: [docs/source/api/python/nn-pytorch.rst:88-98](). [docs/source/api/python/nn-pytorch.rst:137-146]().

Key modules for link prediction and network embedding:

| Module | Description | Task |
|--------|-------------|------|
| `EdgePredictor` | General link prediction scoring | Link prediction |
| `TransE` | Translation-based scoring function | Knowledge graph completion |
| `TransR` | Relation-specific projection scoring | Knowledge graph completion |
| `DeepWalk` | Random walk based embedding | Node embedding |
| `MetaPath2Vec` | Metapath-guided random walks | Heterogeneous node embedding |

Sources: [docs/source/api/python/nn-pytorch.rst:88-98](). [docs/source/api/python/nn-pytorch.rst:137-146]().

## Usage Patterns

DGL neural network modules are designed to be used within PyTorch models. Here's a typical usage pattern for creating a GNN model:

1. Define a model class inheriting from `torch.nn.Module`
2. Initialize graph convolution layers in `__init__`
3. Define the forward pass using the graph convolution operations
4. Optionally add pooling layers for graph-level tasks

```python
import torch.nn as nn
import dgl.nn as dglnn

class GCN(nn.Module):
    def __init__(self, in_feats, h_feats, num_classes):
        super(GCN, self).__init__()
        self.conv1 = dglnn.GraphConv(in_feats, h_feats)
        self.conv2 = dglnn.GraphConv(h_feats, num_classes)
        
    def forward(self, g, features):
        h = self.conv1(g, features)
        h = F.relu(h)
        h = self.conv2(g, h)
        return h
        
class GIN(nn.Module):
    def __init__(self, in_feats, h_feats, num_classes):
        super(GIN, self).__init__()
        self.gin1 = dglnn.GINConv(
            nn.Sequential(nn.Linear(in_feats, h_feats), nn.ReLU()),
            aggregator_type='sum')
        self.gin2 = dglnn.GINConv(
            nn.Sequential(nn.Linear(h_feats, num_classes), nn.ReLU()),
            aggregator_type='sum')
        self.pool = dglnn.AvgPooling()
        
    def forward(self, g, features):
        h = self.gin1(g, features)
        h = self.gin2(g, h)
        h_g = self.pool(g, h)  # For graph-level tasks
        return h_g
```

Sources: [python/dgl/nn/pytorch/conv/graphconv.py](). [python/dgl/nn/pytorch/conv/ginconv.py]().

## Conclusion

DGL's neural network modules provide a comprehensive collection of tools for building graph neural networks. They include implementations of popular graph convolution operations, pooling mechanisms, and specialized modules for heterogeneous graphs, graph transformers, and model explainability. By leveraging these modules, developers can efficiently implement state-of-the-art graph neural network architectures for a wide range of graph-based machine learning tasks.

The modular design of these components allows for easy composition and extension, making DGL a flexible and powerful framework for graph representation learning.

---

