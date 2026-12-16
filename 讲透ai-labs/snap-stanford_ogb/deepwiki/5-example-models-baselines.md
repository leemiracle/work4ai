<!-- source: DeepWiki mcp.deepwiki.com · repo snap-stanford/ogb · page 5 Example Models & Baselines · fetched 2026-11-19 -->

# Example Models & Baselines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/lsc/mag240m/README.md](examples/lsc/mag240m/README.md)
- [examples/lsc/mag240m/correct_and_smooth.py](examples/lsc/mag240m/correct_and_smooth.py)
- [examples/lsc/mag240m/gnn.py](examples/lsc/mag240m/gnn.py)
- [examples/lsc/mag240m/preprocess_correct_and_smooth.py](examples/lsc/mag240m/preprocess_correct_and_smooth.py)
- [examples/lsc/mag240m/preprocess_sgc.py](examples/lsc/mag240m/preprocess_sgc.py)
- [examples/lsc/mag240m/rgnn.py](examples/lsc/mag240m/rgnn.py)
- [examples/lsc/mag240m/root.py](examples/lsc/mag240m/root.py)
- [examples/lsc/mag240m/sgc.py](examples/lsc/mag240m/sgc.py)
- [examples/lsc/mag240m/sign.py](examples/lsc/mag240m/sign.py)
- [examples/lsc/pcqm4m-v2/README.md](examples/lsc/pcqm4m-v2/README.md)
- [examples/lsc/pcqm4m/README.md](examples/lsc/pcqm4m/README.md)
- [examples/lsc/wikikg90m-v2/README.md](examples/lsc/wikikg90m-v2/README.md)
- [examples/lsc/wikikg90m/README.md](examples/lsc/wikikg90m/README.md)

</details>



This page provides an overview of the example models and baseline implementations included in the Open Graph Benchmark (OGB) repository. These example models serve as reference implementations for researchers to understand how to use the OGB datasets and evaluation metrics, as well as baseline performance benchmarks for comparison with novel methods.

## Purpose and Scope

The example models in OGB are organized according to the three main task categories, plus large-scale challenge datasets:

1. Node Property Prediction models
2. Link Property Prediction models
3. Graph Property Prediction models
4. Large Scale Challenge models (MAG240M, PCQM4M/v2, WikiKG90M/v2)

Each implementation demonstrates how to:
- Load and preprocess OGB datasets
- Set up appropriate model architectures
- Train models using the dataset splits provided by OGB
- Evaluate model performance using OGB evaluators
- Generate submission files for test sets

## Model Architecture Overview

The following diagram shows the main categories of example models provided in the OGB repository:

```mermaid
flowchart TD
    subgraph "Example Models"
        A["Node Property Prediction Models"]
        B["Link Property Prediction Models"]
        C["Graph Property Prediction Models"]
        D["Large Scale Challenge Models"]
    end
    
    A --> A1["GNN (GraphSAGE/GAT)"]
    A --> A2["MLP"]
    A --> A3["Label Propagation"]
    A --> A4["SGC"]
    A --> A5["SIGN"]
    A --> A6["MLP+C&S"]
    
    B --> B1["GNN"]
    B --> B2["MLP"]
    B --> B3["Matrix Factorization"]
    
    C --> C1["GIN/GIN-virtual"]
    C --> C2["GCN/GCN-virtual"]
    C --> C3["MLP+Fingerprint"]
    
    D --> D1["MAG240M"]
    D --> D2["PCQM4M/v2"]
    D --> D3["WikiKG90M/v2"]
    
    D1 --> D1_1["GNN (GraphSAGE/GAT)"]
    D1 --> D1_2["RGNN (Relational GNN)"]
    D1 --> D1_3["SGC"]
    D1 --> D1_4["SIGN"]
    D1 --> D1_5["MLP+C&S"]
    
    D2 --> D2_1["GIN/GIN-virtual"]
    D2 --> D2_2["GCN/GCN-virtual"]
    D2 --> D2_3["MLP+Fingerprint"]
    
    D3 --> D3_1["TransE"]
    D3 --> D3_2["ComplEx"]
```

Sources: [examples/lsc/mag240m/README.md](), [examples/lsc/pcqm4m/README.md](), [examples/lsc/pcqm4m-v2/README.md](), [examples/lsc/wikikg90m/README.md]()

## Node Property Prediction Models

Node property prediction models in OGB aim to predict properties of nodes in a graph. The following diagram illustrates the architecture of common node prediction models:

```mermaid
flowchart LR
    subgraph "Node Features"
        Features["Node Feature Matrix"]
    end
    
    subgraph "Graph Structure"
        AdjMatrix["Adjacency Matrix"]
    end
    
    subgraph "Model Architecture"
        subgraph "MLP"
            MLPLayers["Multiple Linear Layers\nwith Activation"]
        end
        
        subgraph "GNN"
            MessagePassing["Message Passing Layers\n(GraphSAGE/GAT)"]
            NeighborSampling["Neighbor Sampling"]
        end
        
        subgraph "SGC"
            Preprocessing["Feature Preprocessing\n(Precomputed Convolutions)"]
            SGCLayers["Linear Prediction Layer"]
        end
    end
    
    subgraph "Prediction"
        Output["Node Class Probabilities"]
    end
    
    Features --> MLPLayers
    Features --> MessagePassing
    Features --> Preprocessing
    
    AdjMatrix --> NeighborSampling
    AdjMatrix --> MessagePassing
    AdjMatrix --> Preprocessing
    
    NeighborSampling --> MessagePassing
    Preprocessing --> SGCLayers
    
    MLPLayers --> Output
    MessagePassing --> Output
    SGCLayers --> Output
```

Sources: [examples/lsc/mag240m/gnn.py](), [examples/lsc/mag240m/sgc.py](), [examples/lsc/mag240m/preprocess_sgc.py]()

### GNN (GraphSAGE/GAT)

The OGB repository provides implementations of GraphSAGE and Graph Attention Networks (GAT) for node property prediction.

Key implementation details:
- Uses neighbor sampling to efficiently handle large graphs
- Implements message passing to aggregate information from neighboring nodes
- Employs PyTorch Lightning for training management

Example GNN class for node prediction:

```python
class GNN(LightningModule):
    def __init__(self, model, in_channels, out_channels, hidden_channels, num_layers, heads=4, dropout=0.5):
        # Initialize model parameters
        # Choose between GraphSAGE and GAT architectures
        if model == 'graphsage':
            self.convs.append(SAGEConv(in_channels, hidden_channels))
        elif model == 'gat':
            self.convs.append(GATConv(in_channels, hidden_channels // heads, heads))
            
        # Forward pass implementation for message passing
        # Training, validation, and test steps
```

Sources: [examples/lsc/mag240m/gnn.py:134-213]()

### Simplified Graph Convolutional Networks (SGC)

SGC simplifies traditional GCNs by precomputing graph convolutions to enhance efficiency.

Key implementation details:
- Feature preprocessing step that performs fixed-order graph convolutions
- Simple MLP for final prediction

Sources: [examples/lsc/mag240m/sgc.py](), [examples/lsc/mag240m/preprocess_sgc.py]()

## Graph Property Prediction Models

Graph property prediction models aim to predict properties of entire graphs, such as molecular properties.

```mermaid
flowchart TD
    Input["Input Graph"]
    Features["Node Features"]
    Structure["Edge Structure"]
    
    subgraph "Model Architecture"
        subgraph "GNN variants"
            GIN["GIN/GIN-virtual\n(Graph Isomorphism Network)"]
            GCN["GCN/GCN-virtual\n(Graph Convolutional Network)"]
        end
        
        subgraph "Alternative Approach"
            MLPFP["MLP + Morgan Fingerprint"]
        end
        
        Readout["Graph-level Readout\n(Sum/Mean/Max Pooling)"]
        Prediction["Prediction Layer"]
    end
    
    Output["Graph Property Prediction"]
    
    Input --> Features
    Input --> Structure
    
    Features --> GIN
    Features --> GCN
    Features --> MLPFP
    
    Structure --> GIN
    Structure --> GCN
    
    GIN --> Readout
    GCN --> Readout
    MLPFP --> Prediction
    
    Readout --> Prediction
    Prediction --> Output
```

Sources: [examples/lsc/pcqm4m/README.md](), [examples/lsc/pcqm4m-v2/README.md]()

### GIN and GCN Models

OGB provides both GIN (Graph Isomorphism Network) and GCN (Graph Convolutional Network) implementations, with variants that include virtual nodes for enhanced graph-level information sharing.

Key implementation details:
- Virtual node variants include an additional node connected to all graph nodes
- Models can be applied to molecular graphs for property prediction

### MLP + Fingerprint

A simpler approach that uses Morgan fingerprints (a molecular feature extraction method) with MLPs.

Sources: [examples/lsc/pcqm4m/README.md](), [examples/lsc/pcqm4m-v2/README.md]()

## Link Property Prediction Models

Link property prediction models aim to predict properties of edges or links between nodes in a graph.

```mermaid
flowchart TD
    subgraph "Input"
        HeadNode["Head Node Features"]
        TailNode["Tail Node Features"]
        Relation["Relation Type"]
    end
    
    subgraph "Model Architecture"
        subgraph "Knowledge Graph Models"
            TransE["TransE\n(Translation-based Embedding)"]
            ComplEx["ComplEx\n(Complex Embedding)"]
        end
        
        subgraph "General Link Models"
            GNN_LP["GNN for Node Embedding"]
            MF["Matrix Factorization"]
            MLP_LP["MLP on Node Feature Pairs"]
        end
        
        Scoring["Scoring Function"]
    end
    
    Output["Link Property Prediction"]
    
    HeadNode --> TransE
    HeadNode --> ComplEx
    HeadNode --> GNN_LP
    HeadNode --> MLP_LP
    
    TailNode --> TransE
    TailNode --> ComplEx
    TailNode --> GNN_LP
    TailNode --> MLP_LP
    
    Relation --> TransE
    Relation --> ComplEx
    
    TransE --> Scoring
    ComplEx --> Scoring
    GNN_LP --> Scoring
    MLP_LP --> Scoring
    MF --> Scoring
    
    Scoring --> Output
```

Sources: [examples/lsc/wikikg90m/README.md]()

### Knowledge Graph Models

For knowledge graph completion tasks, OGB provides implementations of:

1. **TransE**: Translational distance model that represents relations as translations in embedding space
2. **ComplEx**: Complex embedding model that uses complex-valued embeddings to model asymmetric relations

Each model can use different encoder strategies:
- **Shallow**: Directly learns embeddings from scratch
- **RoBERTa**: Uses pre-trained RoBERTa embeddings
- **Concat**: Combines both shallow and RoBERTa embeddings

Sources: [examples/lsc/wikikg90m/README.md]()

## Large Scale Challenge Models

The OGB repository provides specialized implementations for large-scale challenge datasets.

### MAG240M Models

MAG240M (Microsoft Academic Graph with 240 million nodes) is a large-scale heterogeneous academic graph. The following diagram shows the major model architectures implemented for this dataset:

```mermaid
flowchart TD
    Input["MAG240M Dataset\n(Papers, Authors, Institutions)"]
    
    subgraph "Homogeneous Models"
        GNN["GNN\n(GraphSAGE/GAT)"]
        SGC["SGC\n(Simplified Graph Conv.)"]
        SIGN["SIGN\n(Scalable Inception GNN)"]
        MLP["MLP\n(Graph-Agnostic)"]
        LP["Label Propagation"]
        CS["MLP+C&S\n(Correct & Smooth)"]
    end
    
    subgraph "Heterogeneous Models"
        RGNN["RGNN\n(Relational GNN)"]
    end
    
    subgraph "Sampling Strategy"
        NeighborSample["Neighbor Sampling"]
    end
    
    Output["Paper Class Prediction"]
    
    Input --> GNN
    Input --> SGC
    Input --> SIGN
    Input --> MLP
    Input --> LP
    Input --> CS
    Input --> RGNN
    
    GNN --> NeighborSample
    RGNN --> NeighborSample
    
    GNN --> Output
    SGC --> Output
    SIGN --> Output
    MLP --> Output
    LP --> Output
    CS --> Output
    RGNN --> Output
```

Sources: [examples/lsc/mag240m/README.md](), [examples/lsc/mag240m/gnn.py](), [examples/lsc/mag240m/rgnn.py]()

#### RGNN (Relational GNN)

The RGNN model is specifically designed to handle heterogeneous graphs by processing different relation types separately.

Key implementation details:
- Processes each relation type with a dedicated GNN layer
- Supports both relational GraphSAGE and relational GAT variants
- Uses neighbor sampling for scalability to large graphs

Example RGNN implementation:

```python
class RGNN(LightningModule):
    def __init__(self, model, in_channels, out_channels, hidden_channels, num_relations, num_layers, heads=4, dropout=0.5):
        # Initialize model parameters
        # Choose between relational GraphSAGE and relational GAT
        if model == 'rgraphsage':
            self.convs.append(
                ModuleList([
                    SAGEConv(in_channels, hidden_channels, root_weight=False)
                    for _ in range(num_relations)
                ]))
        elif model == 'rgat':
            self.convs.append(
                ModuleList([
                    GATConv(in_channels, hidden_channels // heads, heads, add_self_loops=False)
                    for _ in range(num_relations)
                ]))
                
        # Forward pass implementation for relation-specific message passing
```

Sources: [examples/lsc/mag240m/rgnn.py:286-390]()

### PCQM4M/v2 Models

PCQM4M is a quantum chemistry dataset for molecular property prediction. The models include:

1. **GIN/GIN-virtual**: Graph Isomorphism Networks for molecular graph processing
2. **GCN/GCN-virtual**: Graph Convolutional Networks for molecular graph processing
3. **MLP+Fingerprint**: Using Morgan fingerprints with MLPs for molecular property prediction

Sources: [examples/lsc/pcqm4m/README.md](), [examples/lsc/pcqm4m-v2/README.md]()

### WikiKG90M/v2 Models

WikiKG90M is a knowledge graph completion dataset. The models include:

1. **TransE**: With different encoder strategies (Shallow, RoBERTa, Concat)
2. **ComplEx**: With different encoder strategies (Shallow, RoBERTa, Concat)

Sources: [examples/lsc/wikikg90m/README.md](), [examples/lsc/wikikg90m-v2/README.md]()

## Performance Benchmarks

The following tables summarize the performance of baseline models on OGB large-scale challenge datasets:

### MAG240M Performance

| Model | Valid Accuracy (%) | Test Accuracy (%)* | #Parameters | Hardware |
|:------|:-------------------|:-------------------|:------------|:---------|
| MLP | 52.67 | 52.73 | 0.5M | GeForce RTX 2080 Ti (11GB GPU) |
| Label Propagation | 58.44 | 56.29 | 0 | --- |
| SGC | 65.82 | 65.29 | 0.7M | GeForce RTX 2080 Ti (11GB GPU) |
| SIGN | 66.64 | 66.09 | 3.8M | GeForce RTX 2080 Ti (11GB GPU) |
| MLP+C&S | 66.98 | 66.18 | 0.5M | GeForce RTX 2080 Ti (11GB GPU) |
| GraphSAGE | 66.79 | 66.28 | 4.9M | GeForce RTX 2080 Ti (11GB GPU) |
| GAT | 67.15 | 66.80 | 4.9M | GeForce RTX 2080 Ti (11GB GPU) |
| R-GraphSAGE | 69.86 | 68.94 | 12.2M | GeForce RTX 2080 Ti (11GB GPU) |
| R-GAT | 70.02 | 69.42 | 12.3M | GeForce RTX 2080 Ti (11GB GPU) |

Sources: [examples/lsc/mag240m/README.md]()

### PCQM4Mv2 Performance

| Model | Valid MAE | Test-dev MAE* | #Parameters | Hardware |
|:------|:----------|:--------------|:------------|:---------|
| GIN | 0.1195 | 0.1218 | 3.8M | GeForce RTX 2080 (11GB GPU) |
| GIN-virtual | 0.1083 | 0.1084 | 6.7M | GeForce RTX 2080 (11GB GPU) |
| GCN | 0.1379 | 0.1398 | 2.0M | GeForce RTX 2080 (11GB GPU) |
| GCN-virtual | 0.1153 | 0.1152 | 4.9M | GeForce RTX 2080 (11GB GPU) |
| MLP+Fingerprint | 0.1753 | 0.1760 | 16.1M | GeForce RTX 2080 (11GB GPU) |

Sources: [examples/lsc/pcqm4m-v2/README.md]()

### WikiKG90M Performance

| Model | Valid MRR | Test MRR* | #Parameters | Hardware |
|:------|:----------|:----------|:------------|:---------|
| TransE-Shallow | 0.7559 | 0.7412 | 17.4B | Tesla P100 (16GB GPU) |
| ComplEx-Shallow | 0.6142 | 0.5883 | 17.4B | Tesla P100 (16GB GPU) |
| TransE-RoBERTa | 0.6039 | 0.6288 | 0.3M | Tesla P100 (16GB GPU) |
| ComplEx-RoBERTa | 0.7052 | 0.7186 | 0.3M | Tesla P100 (16GB GPU) |
| TransE-Concat | 0.8494 | 0.8548 | 17.4B | Tesla P100 (16GB GPU) |
| ComplEx-Concat | 0.8425 | 0.8637 | 17.4B | Tesla P100 (16GB GPU) |

Sources: [examples/lsc/wikikg90m/README.md]()

\* Test metrics are evaluated on the hidden test sets.

## Usage Examples

To use the example models, you typically need to:

1. Install the required dependencies
2. Download the respective dataset through OGB
3. Run the training script with appropriate parameters

For example, to train a GNN model on the MAG240M dataset:

```bash
python gnn.py --device=0 --model=gat
```

And to evaluate the model on the test set:

```bash
python gnn.py --device=0 --model=gat --evaluate
```

Each model directory contains a README file with specific instructions for training and evaluation.

Sources: [examples/lsc/mag240m/README.md](), [examples/lsc/pcqm4m/README.md](), [examples/lsc/wikikg90m/README.md]()

---

