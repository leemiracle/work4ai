<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/examples · page 7 Graph Neural Networks · fetched 2026-11-19 -->

# Graph Neural Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/source/index.rst](docs/source/index.rst)
- [gat/README.md](gat/README.md)
- [gat/main.py](gat/main.py)
- [gcn/README.md](gcn/README.md)
- [gcn/main.py](gcn/main.py)

</details>



## Purpose and Scope

This document provides an overview of Graph Neural Network (GNN) implementations available in the PyTorch examples repository. It covers the theoretical foundations, architectures, implementation details, and usage of Graph Convolutional Networks (GCN) and Graph Attention Networks (GAT) for semi-supervised node classification on graph-structured data. The examples demonstrate how to use PyTorch to implement state-of-the-art graph neural network architectures for learning on graph data.

## Introduction to Graph Neural Networks

Graph Neural Networks are deep learning models designed to process data represented as graphs. Unlike traditional neural networks that operate on regular grid-like structures (e.g., images) or sequences (e.g., text), GNNs can directly operate on graph-structured data, where entities (nodes) have complex relationships (edges) with each other.

```mermaid
graph TD
    subgraph "Graph Neural Network Types"
        GNN["Graph Neural Networks"] --> GCN["Graph Convolutional Networks"]
        GNN --> GAT["Graph Attention Networks"]
        GNN --> GraphSAGE["GraphSAGE (Not Implemented)"]
        GNN --> GIN["Graph Isomorphism Networks (Not Implemented)"]
    end
    
    subgraph "Applications"
        GNN --> NodeClass["Node Classification"]
        GNN --> LinkPred["Link Prediction (Not Implemented)"]
        GNN --> GraphClass["Graph Classification (Not Implemented)"]
    end
    
    subgraph "Available Implementations"
        GCN --> CoraGCN["GCN on Cora Dataset"]
        GAT --> CoraGAT["GAT on Cora Dataset"]
    end
```

Sources: [gat/README.md:1-15](), [gcn/README.md:1-6]()

## Common Components

### Cora Dataset

Both GCN and GAT implementations use the Cora dataset, a standard benchmark for graph-based machine learning tasks. The dataset consists of scientific publications, where:
- Nodes represent papers
- Edges represent citation relationships
- Each paper has a feature vector (binary word attributes)
- Each paper belongs to one of seven classes

The dataset is automatically downloaded, preprocessed, and ready to use in both examples.

```mermaid
graph LR
    subgraph "Cora Dataset Structure"
        Papers["Papers (Nodes)"] -->|"has"| Features["Binary Word Features"]
        Papers -->|"belongs to"| Classes["7 Classes"]
        Papers -->|"cites"| Papers
    end
    
    subgraph "Dataset Loading Process"
        Download["Download from\nlinqs-data.soe.ucsc.edu"] --> Extract["Extract .tgz File"]
        Extract --> ParseContent["Parse cora.content\n(Node Features & Labels)"]
        Extract --> ParseCites["Parse cora.cites\n(Edge Information)"]
        ParseContent --> CreateFeatures["Create Feature Matrix"]
        ParseCites --> CreateAdjMat["Create Adjacency Matrix"]
        CreateFeatures --> Normalize["Normalize Features"]
        CreateAdjMat --> AddSelfLoops["Add Self-Loops"]
        AddSelfLoops --> NormalizeAdj["Normalize Adjacency Matrix"]
    end
```

Sources: [gcn/main.py:115-166](), [gat/main.py:209-250]()

### Data Processing and Training

Both implementations follow a similar procedure for data processing and model training:

1. The adjacency matrix is normalized using the renormalization trick: Â = D^(-1/2) * (A + I) * D^(-1/2), where A is the adjacency matrix, I is the identity matrix (self-loops), and D is the degree matrix.
2. The dataset is split into training, validation, and test sets.
3. The model is trained using the Adam optimizer with weight decay for regularization.
4. The model is evaluated on the validation set during training and on the test set after training.

| Component | GCN | GAT |
|-----------|-----|-----|
| Default Hidden Dimensions | 16 | 64 |
| Default Learning Rate | 0.01 | 0.005 |
| Default Weight Decay | 5e-4 | 5e-4 |
| Default Dropout | 0.5 | 0.6 |
| Default Training Epochs | 200 | 300 |
| Activation Function | ReLU | ELU |

Sources: [gcn/main.py:200-263](), [gat/main.py:256-285](), [gat/main.py:289-375]()

## Graph Convolutional Networks (GCN)

### Architecture Overview

Graph Convolutional Networks apply convolutional operations on graph-structured data by aggregating information from neighboring nodes to update node representations. The GCN implementation follows the architecture described in "Semi-Supervised Classification with Graph Convolutional Networks" by Kipf and Welling.

```mermaid
graph TD
    subgraph "GCN Architecture"
        InputFeatures["Input Node Features\n(h⁰)"] --> GC1["GraphConv Layer 1"]
        AdjMatrix["Normalized Adjacency Matrix\n(Â)"] --> GC1
        GC1 --> ReLU["ReLU Activation"]
        ReLU --> Dropout["Dropout"]
        Dropout --> GC2["GraphConv Layer 2"]
        AdjMatrix --> GC2
        GC2 --> LogSoftmax["Log Softmax"]
        LogSoftmax --> Output["Output Class Probabilities"]
    end
    
    subgraph "GraphConv Layer Operation"
        H["Node Features\n(h^l)"] --> MatMul1["Matrix Multiplication\nWith Weight (W)"]
        MatMul1 --> Support["Support\n(h^l·W)"]
        ÂMatrix["Normalized Adjacency Matrix\n(Â)"] --> MatMul2["Sparse Matrix Multiplication\nWith Support"]
        Support --> MatMul2
        MatMul2 --> AddBias["Add Bias (Optional)"]
        AddBias --> NewFeatures["New Node Features\n(h^(l+1))"]
    end
```

Sources: [gcn/main.py:14-65](), [gcn/main.py:67-112]()

### Implementation Details

The GCN model is implemented with two main classes:

1. `GraphConv`: Implements the graph convolution operation
   - Takes node features and normalized adjacency matrix as input
   - Applies the transformation: H' = Â * H * W
   - Optionally adds a bias term

2. `GCN`: Implements the complete GCN model
   - Contains two `GraphConv` layers
   - First layer followed by ReLU activation and dropout
   - Second layer followed by log-softmax activation for classification

The core message-passing equation in GCN is:

H^(l+1) = σ(D^(-1/2) * (A + I) * D^(-1/2) * H^(l) * W^(l))

Where:
- H^(l) is the node feature matrix at layer l
- A is the adjacency matrix
- I is the identity matrix (self-loops)
- D is the degree matrix
- W^(l) is the learnable weight matrix at layer l
- σ is the activation function (ReLU)

Sources: [gcn/main.py:14-112]()

### Usage Example

To train and evaluate the GCN model on the Cora dataset:

```bash
python main.py --epochs 200 --lr 0.01 --l2 5e-4 --dropout-p 0.5 --hidden-dim 16 --val-every 20
```

The implementation achieves approximately 82.5% classification accuracy on the test set after 200 epochs of training.

Sources: [gcn/README.md:27-34]()

## Graph Attention Networks (GAT)

### Architecture Overview

Graph Attention Networks extend GCNs by introducing an attention mechanism that allows nodes to weigh the importance of their neighbors differently. Unlike GCNs which use a fixed weighting scheme based on the graph structure, GATs learn adaptive weights through self-attention.

```mermaid
graph TD
    subgraph "GAT Architecture"
        InputFeatures["Input Node Features\n(h⁰)"] --> GA1["GraphAttention Layer 1\n(8 Attention Heads)"]
        AdjMatrix["Adjacency Matrix"] --> GA1
        GA1 --> ELU["ELU Activation"]
        ELU --> GA2["GraphAttention Layer 2\n(1 Attention Head)"]
        AdjMatrix --> GA2
        GA2 --> LogSoftmax["Log Softmax"]
        LogSoftmax --> Output["Output Class Probabilities"]
    end
    
    subgraph "GraphAttention Layer Operation"
        H["Node Features\n(h^l)"] --> Transform["Linear Transformation\n(W·h)"]
        Transform --> MultiHead["Multi-Head Attention"]
        MultiHead --> AttentionScores["Attention Scores\n(LeakyReLU(a^T[W·h_i||W·h_j]))"]
        AttentionScores --> MaskNonNeighbors["Mask Non-Neighbors\n(-9e16 for non-edges)"]
        MaskNonNeighbors --> Softmax["Softmax Over Neighbors"]
        Softmax --> WeightedAgg["Weighted Aggregation\n(Σ_j α_ij·W·h_j)"]
        WeightedAgg --> ConcatOrAvg["Concatenate or Average\nAttention Heads"]
    end
```

Sources: [gat/main.py:18-137](), [gat/main.py:143-203]()

### Implementation Details

The GAT model is implemented with two main classes:

1. `GraphAttentionLayer`: Implements the graph attention mechanism
   - Computes attention coefficients between nodes
   - Applies masked softmax to focus only on existing edges
   - Aggregates neighbor features using learned attention weights
   - Supports multi-head attention with concatenation or averaging

2. `GAT`: Implements the complete GAT model
   - Contains two `GraphAttentionLayer` layers
   - First layer with 8 attention heads followed by ELU activation
   - Second layer with a single attention head followed by log-softmax activation for classification

The core attention mechanism in GAT is defined by:

e_ij = LeakyReLU(a^T [W h_i || W h_j])
α_ij = softmax_j(e_ij) = exp(e_ij) / Σ_k(exp(e_ik))
h_i' = σ(Σ_j(α_ij W h_j))

Where:
- h_i is the feature vector of node i
- W is a learnable weight matrix
- a is a learnable attention vector
- α_ij is the attention coefficient from node i to node j
- σ is the activation function (ELU)

Sources: [gat/main.py:18-137](), [gat/main.py:143-203]()

### Usage Example

To train and evaluate the GAT model on the Cora dataset:

```bash
python main.py --epochs 300 --lr 0.005 --l2 5e-4 --dropout-p 0.6 --num-heads 8 --hidden-dim 64 --val-every 20
```

The implementation achieves approximately 81.25% classification accuracy on the test set after 300 epochs of training.

Sources: [gat/README.md:63-94](), [gat/README.md:99-100]()

## Comparison Between GCN and GAT

```mermaid
graph LR
    subgraph "Message Passing Comparison"
        subgraph "GCN"
            GCN_Node["Node i"] -->|"Fixed Weights\n(Based on Degree)"| GCN_Agg["Aggregation"]
            GCN_Agg --> GCN_Update["Updated\nRepresentation"]
        end
        
        subgraph "GAT"
            GAT_Node["Node i"] -->|"Learned Attention\nWeights"| GAT_Agg["Aggregation"]
            GAT_Agg --> GAT_Update["Updated\nRepresentation"]
        end
    end
```

| Aspect | GCN | GAT |
|--------|-----|-----|
| Message Passing | Equally weights neighbors based on degree | Uses learned attention weights for neighbors |
| Complexity | O(E) (E = number of edges) | O(E × F) (F = number of features) |
| Parameters | Fewer parameters | More parameters (attention mechanism) |
| Inductive Learning | Limited capability | Better capability through attention |
| Architecture | Two Graph Convolution layers | Two Graph Attention layers with multi-head attention |
| Implementation | `GraphConv` class | `GraphAttentionLayer` class |
| Default Performance | ~82.5% on Cora | ~81.25% on Cora |

Sources: [gcn/main.py:14-112](), [gat/main.py:18-203]()

## Running the Examples

Both GCN and GAT examples can be run directly from the command line with customizable hyperparameters. The examples will:
1. Automatically download the Cora dataset
2. Preprocess the data
3. Train the model
4. Evaluate on validation and test sets

### GCN Example

```bash
cd gcn
python main.py --epochs 200 --lr 0.01 --l2 5e-4 --dropout-p 0.5 --hidden-dim 16
```

### GAT Example

```bash
cd gat
python main.py --epochs 300 --lr 0.005 --l2 5e-4 --dropout-p 0.6 --num-heads 8 --hidden-dim 64
```

Sources: [gcn/main.py:200-263](), [gat/main.py:289-375]()

---

