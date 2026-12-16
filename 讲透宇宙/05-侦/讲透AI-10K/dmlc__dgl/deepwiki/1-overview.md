<!-- source: DeepWiki mcp.deepwiki.com · repo dmlc/dgl · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/.gitignore](docs/.gitignore)
- [docs/source/api/python/index.rst](docs/source/api/python/index.rst)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/install/index.rst](docs/source/install/index.rst)
- [examples/pytorch/sgc/README.md](examples/pytorch/sgc/README.md)
- [tutorials/models/1_gnn/README.txt](tutorials/models/1_gnn/README.txt)
- [tutorials/models/2_small_graph/README.txt](tutorials/models/2_small_graph/README.txt)
- [tutorials/models/3_generative_model/README.txt](tutorials/models/3_generative_model/README.txt)
- [tutorials/models/4_old_wines/7_transformer.py](tutorials/models/4_old_wines/7_transformer.py)
- [tutorials/models/4_old_wines/README.txt](tutorials/models/4_old_wines/README.txt)
- [tutorials/models/README.txt](tutorials/models/README.txt)

</details>



This document provides an introduction to the Deep Graph Library (DGL), a Python framework designed for efficient deep learning on graphs. DGL enables the easy implementation of Graph Neural Network (GNN) models on top of existing deep learning frameworks, with a focus on performance, flexibility, and scalability.

For detailed installation instructions, see [Installation](#1.1). For an in-depth look at DGL's architecture, see [Architecture Overview](#1.2).

## Purpose and Scope

DGL is a framework-agnostic library that simplifies the development of deep learning models for graph-structured data. It offers:

1. A versatile graph data structure that can represent both homogeneous and heterogeneous graphs
2. Efficient message passing primitives for implementing Graph Neural Networks
3. High-performance sampling and data loading through GraphBolt
4. Distributed training capabilities for large-scale graphs
5. A comprehensive set of pre-implemented GNN layers and models

DGL supports PyTorch, MXNet, and TensorFlow as backend frameworks, allowing users to work with their preferred deep learning tools while taking advantage of DGL's graph-specific optimizations.

Sources: [README.md:14-20](), [docs/source/index.rst:81-86]()

## High-Level Architecture

```mermaid
flowchart TD
    subgraph "User Applications"
        GNN["Graph Neural Networks"]
        GraphTasks["Graph Learning Tasks<br>(Node/Edge/Graph-level)"]
    end

    subgraph "DGL Framework"
        Core["Core DGL<br>(DGLGraph, Operations)"]
        GraphBolt["GraphBolt<br>(Fast Sampling & Data Loading)"]
        Distributed["Distributed Processing<br>(Partitioning, Multi-GPU/Machine)"]
        NN["Neural Network Modules<br>(GNN Layers, Models)"]
        
        Core --> GraphBolt
        Core --> Distributed
        Core --> NN
    end

    subgraph "Backend Frameworks"
        PyTorch["PyTorch"]
        MXNet["MXNet"]
        TensorFlow["TensorFlow"]
    end
    
    GNN --> NN
    GraphTasks --> Core
    
    Core --> PyTorch
    Core --> MXNet
    Core --> TensorFlow
```

DGL's architecture consists of several key components. At its core is the `DGLGraph` data structure and associated operations. Built on top of this foundation are three specialized systems: GraphBolt for efficient data loading and sampling, Distributed Processing for scaling to large graphs, and Neural Network Modules for implementing GNN layers and models. DGL is designed to work with multiple backend frameworks (PyTorch, MXNet, and TensorFlow), allowing users to integrate it with their preferred deep learning ecosystem.

Sources: [README.md:16-20](), [README.md:24-39]()

## Core Components

### DGLGraph

The central data structure in DGL is `DGLGraph`, which can represent both homogeneous and heterogeneous graphs. A homogeneous graph contains nodes and edges of a single type, while a heterogeneous graph contains multiple types of nodes and edges. `DGLGraph` efficiently stores graph topology, node features, and edge features, and can reside on either CPU or GPU memory.

Key characteristics of `DGLGraph`:
- Support for both homogeneous and heterogeneous graphs
- Efficient storage of node and edge features
- GPU-accelerated operations
- Support for batching multiple graphs together
- Dynamic graph modifications (adding/removing nodes and edges)

```mermaid
classDiagram
    class DGLGraph {
        +num_nodes() int
        +num_edges() int
        +add_nodes(num)
        +add_edges(u, v)
        +ndata: NodeFeatures
        +edata: EdgeFeatures
        +in_degrees()
        +out_degrees()
        +to(device)
    }
    
    class NodeFeatures {
        +__getitem__(key)
        +__setitem__(key, value)
        +keys()
    }
    
    class EdgeFeatures {
        +__getitem__(key)
        +__setitem__(key, value)
        +keys()
    }
    
    DGLGraph --> NodeFeatures : contains
    DGLGraph --> EdgeFeatures : contains
```

`DGLGraph` provides a flexible interface for storing and accessing node and edge features through dictionary-like attributes `ndata` and `edata`. These features can be tensors from any supported backend (PyTorch, MXNet, or TensorFlow).

Sources: [README.md:24-26](), [docs/source/index.rst:45]()

### Message Passing Framework

At the heart of DGL's graph neural network implementation is the message passing paradigm, which consists of three key steps:

1. **Message Function**: Computes messages along each edge based on source and destination node features and edge features
2. **Reduce Function**: Aggregates messages from neighboring nodes (can be sum, mean, max, etc.)
3. **Update Function**: Updates node representations using the aggregated messages

```mermaid
flowchart LR
    subgraph "Message Passing"
        direction TB
        Message["Message Function<br>Compute messages on edges"]
        Reduce["Reduce Function<br>Aggregate neighbor messages"]
        Update["Update Function<br>Update node features"]
        
        Message --> Reduce --> Update
    end
    
    subgraph "DGL API"
        direction TB
        SendFunc["g.send_and_recv()<br>g.update_all()"]
        BuiltInFunc["fn.copy_u()<br>fn.sum()<br>fn.mean()"]
        CustomFunc["User-defined functions"]
        
        SendFunc --> BuiltInFunc
        SendFunc --> CustomFunc
    end
    
    Message <-.-> SendFunc
    Reduce <-.-> SendFunc
    Update <-.-> SendFunc
```

DGL provides a flexible API for implementing this paradigm through functions like `g.send_and_recv()` and `g.update_all()`. Users can utilize built-in message, reduce, and update functions or define custom ones.

Sources: [README.md:26-27](), [tutorials/models/4_old_wines/7_transformer.py:226-237]()

## Neural Network Modules

DGL offers a comprehensive set of pre-implemented graph neural network layers and modules that can be easily integrated into deep learning pipelines.

```mermaid
flowchart TD
    subgraph "DGL NN Modules"
        direction TB
        GCN["GraphConv<br>(Graph Convolutional Network)"]
        GAT["GATConv<br>(Graph Attention Network)"]
        SAGE["SAGEConv<br>(GraphSAGE)"]
        RGCN["RelGraphConv<br>(Relational GCN)"]
        GT["GraphTransformer<br>(Graph Transformer)"]
        
        Pool["Global Pooling<br>(GlobalAttentionPooling, etc.)"]
        Utils["Utilities<br>(Sequential, etc.)"]
    end
    
    subgraph "Backend Integration"
        PyT["PyTorch Modules"]
        MXN["MXNet Modules"]
        TF["TensorFlow Modules"]
    end
    
    GCN --> PyT
    GAT --> PyT
    SAGE --> PyT
    RGCN --> PyT
    GT --> PyT
    Pool --> PyT
    Utils --> PyT
    
    GCN --> MXN
    GAT --> MXN
    SAGE --> MXN
    RGCN --> MXN
    Pool --> MXN
    Utils --> MXN
    
    GCN --> TF
    GAT --> TF
    SAGE --> TF
    Pool --> TF
    Utils --> TF
```

These modules implement popular graph neural network architectures:
- **Graph Convolutional Networks (GCN)**: Neighborhood aggregation using spectral convolutions
- **Graph Attention Networks (GAT)**: Attention-based aggregation of neighborhood information
- **GraphSAGE**: Inductive representation learning through neighborhood sampling
- **Relational GCN**: Support for multiple edge types in heterogeneous graphs
- **Graph Transformers**: Combining self-attention mechanisms with graph structure

Each layer is implemented for all supported backends, allowing seamless integration with existing deep learning workflows.

Sources: [README.md:31-32](), [docs/source/index.rst:50-52](), [tutorials/models/1_gnn/README.txt:4-37]()

## High-Performance Features

### GraphBolt Data Loading System

GraphBolt is DGL's high-performance system for graph sampling and data loading, designed to efficiently handle large-scale graphs.

```mermaid
flowchart TB
    subgraph "GraphBolt Components"
        Graph["FusedCSCSamplingGraph<br>(Optimized Graph Structure)"]
        Sampler["NeighborSampler<br>(Efficient Graph Sampling)"]
        Fetcher["FeatureFetcher<br>(Feature Management)"]
        MiniBatch["MiniBatch<br>(Data Organization)"]
        ItemSet["ItemSet/HeteroItemSet<br>(Data Collection)"]
        DataLoader["DataLoader<br>(Data Loading Pipeline)"]
        
        Graph --> Sampler
        ItemSet --> Sampler
        Sampler --> MiniBatch
        Fetcher --> MiniBatch
        MiniBatch --> DataLoader
    end
    
    subgraph "Performance Optimizations"
        GPU["GPU Acceleration"]
        Async["Asynchronous Operations"]
        Caching["Feature Caching"]
    end
    
    Sampler --> GPU
    Sampler --> Async
    Fetcher --> Caching
    Fetcher --> Async
```

Key features of GraphBolt:
- **Efficient Graph Structure**: Optimized storage format for fast neighborhood access
- **Sampling Algorithms**: Various sampling strategies (neighbor sampling, layer sampling, etc.)
- **Feature Management**: Efficient loading and caching of node and edge features
- **GPU Acceleration**: Hardware-accelerated sampling operations
- **Asynchronous Processing**: Overlapping data loading with computation

GraphBolt is particularly useful for training GNNs on large graphs where full-batch training is infeasible.

Sources: [README.md:38-39]()

### Distributed Graph Processing

DGL provides capabilities for distributed training on graphs that are too large to fit in a single machine's memory.

```mermaid
flowchart TD
    subgraph "Distributed Components"
        Partition["Graph Partitioning<br>(partition_graph)"]
        DistGraph["DistGraph<br>(Distributed Graph View)"]
        KVStore["KVStore<br>(Distributed Key-Value Store)"]
        RPC["RPC<br>(Remote Procedure Calls)"]
        Services["Graph Services<br>(Distributed Sampling, Subgraphs)"]
    end
    
    subgraph "Execution Modes"
        Standalone["Standalone Mode<br>(Single Machine)"]
        Distributed["Distributed Mode<br>(Multiple Machines)"]
    end
    
    Partition --> DistGraph
    DistGraph --> KVStore
    DistGraph --> RPC
    KVStore --> RPC
    RPC --> Services
    
    DistGraph --> Standalone
    DistGraph --> Distributed
```

Key components of the distributed system:
- **Graph Partitioning**: Algorithms to divide large graphs across machines
- **DistGraph**: Distributed view of a partitioned graph
- **KVStore**: Distributed storage for node and edge features
- **RPC**: Communication between machines for coordinated computation
- **Distributed Sampling**: Efficient sampling algorithms for distributed settings

These components enable training on billion-node graphs across multiple machines.

Sources: [README.md:38-39]()

## Typical DGL Workflow

```mermaid
flowchart LR
    Load["Load/Create Graph<br>(DGLGraph)"] --> Transform["Transform Graph<br>(add self-loops, normalize)"]
    Transform --> Features["Prepare Node/Edge Features"]
    Features --> Sample["Sample Subgraphs<br>(for mini-batch training)"]
    Sample --> Forward["Forward Pass<br>(through GNN layers)"]
    Forward --> Output["Generate Outputs<br>(node/edge/graph embeddings)"]
    Output --> Loss["Compute Loss"]
    Loss --> Backward["Backward Pass<br>(update parameters)"]
    Backward --> Sample
```

A typical workflow in DGL involves:
1. Loading or creating a graph using the `DGLGraph` API
2. Transforming the graph as needed (e.g., adding self-loops, normalizing)
3. Preparing node and edge features
4. For large graphs, sampling subgraphs for mini-batch training
5. Running the forward pass through GNN layers
6. Computing loss and updating model parameters
7. Repeating steps 4-6 for training

DGL provides comprehensive support for each of these steps, making it easy to implement complex GNN architectures.

Sources: [README.md:45-57]()

## Backend Framework Selection

DGL supports multiple backend deep learning frameworks. The framework can be selected through:

1. Environment variable: `DGLBACKEND=[BACKEND]`
2. Configuration file: `~/.dgl/config.json`

Currently, supported backends are:
- PyTorch (`pytorch`)
- MXNet (`mxnet`)
- TensorFlow (`tensorflow`)

PyTorch is the most comprehensively supported backend with the full range of DGL features.

Sources: [docs/source/install/index.rst:174-189]()

## Getting Started

To install DGL, you can use either conda or pip:

```bash
# Using conda
conda install -c dglteam dgl

# Using pip
pip install dgl
```

For GPU support, specific versions are available:

```bash
# Using conda with CUDA 11.7
conda install -c dglteam dgl-cuda11.7

# Using pip with CUDA 11.7
pip install dgl-cuda11.7
```

After installation, you can verify the setup and select the backend:

```python
import dgl
print(dgl.__version__)  # Check version
```

For a quick introduction to DGL's core concepts, see the Blitz tutorial available in the documentation.

Sources: [README.md:42-43](), [docs/source/install/index.rst:22-26]()

---

