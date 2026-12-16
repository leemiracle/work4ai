<!-- source: DeepWiki mcp.deepwiki.com · repo dmlc/dgl · page 3 GraphBolt · fetched 2026-11-19 -->

# GraphBolt

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphbolt/include/graphbolt/cuda_sampling_ops.h](graphbolt/include/graphbolt/cuda_sampling_ops.h)
- [graphbolt/include/graphbolt/fused_csc_sampling_graph.h](graphbolt/include/graphbolt/fused_csc_sampling_graph.h)
- [graphbolt/include/graphbolt/fused_sampled_subgraph.h](graphbolt/include/graphbolt/fused_sampled_subgraph.h)
- [graphbolt/src/cuda/expand_indptr.cu](graphbolt/src/cuda/expand_indptr.cu)
- [graphbolt/src/cuda/extension/gpu_graph_cache.cu](graphbolt/src/cuda/extension/gpu_graph_cache.cu)
- [graphbolt/src/cuda/extension/gpu_graph_cache.h](graphbolt/src/cuda/extension/gpu_graph_cache.h)
- [graphbolt/src/cuda/insubgraph.cu](graphbolt/src/cuda/insubgraph.cu)
- [graphbolt/src/cuda/neighbor_sampler.cu](graphbolt/src/cuda/neighbor_sampler.cu)
- [graphbolt/src/expand_indptr.cc](graphbolt/src/expand_indptr.cc)
- [graphbolt/src/expand_indptr.h](graphbolt/src/expand_indptr.h)
- [graphbolt/src/fused_csc_sampling_graph.cc](graphbolt/src/fused_csc_sampling_graph.cc)
- [graphbolt/src/index_select.cc](graphbolt/src/index_select.cc)
- [graphbolt/src/index_select.h](graphbolt/src/index_select.h)
- [graphbolt/src/python_binding.cc](graphbolt/src/python_binding.cc)
- [graphbolt/src/utils.h](graphbolt/src/utils.h)
- [python/dgl/graphbolt/dataloader.py](python/dgl/graphbolt/dataloader.py)
- [python/dgl/graphbolt/feature_fetcher.py](python/dgl/graphbolt/feature_fetcher.py)
- [python/dgl/graphbolt/impl/fused_csc_sampling_graph.py](python/dgl/graphbolt/impl/fused_csc_sampling_graph.py)
- [python/dgl/graphbolt/impl/gpu_graph_cache.py](python/dgl/graphbolt/impl/gpu_graph_cache.py)
- [python/dgl/graphbolt/impl/in_subgraph_sampler.py](python/dgl/graphbolt/impl/in_subgraph_sampler.py)
- [python/dgl/graphbolt/impl/neighbor_sampler.py](python/dgl/graphbolt/impl/neighbor_sampler.py)
- [python/dgl/graphbolt/impl/uniform_negative_sampler.py](python/dgl/graphbolt/impl/uniform_negative_sampler.py)
- [python/dgl/graphbolt/minibatch_transformer.py](python/dgl/graphbolt/minibatch_transformer.py)
- [python/dgl/graphbolt/negative_sampler.py](python/dgl/graphbolt/negative_sampler.py)
- [python/dgl/graphbolt/subgraph_sampler.py](python/dgl/graphbolt/subgraph_sampler.py)
- [tests/python/pytorch/graphbolt/impl/test_fused_csc_sampling_graph.py](tests/python/pytorch/graphbolt/impl/test_fused_csc_sampling_graph.py)
- [tests/python/pytorch/graphbolt/impl/test_gpu_graph_cache.py](tests/python/pytorch/graphbolt/impl/test_gpu_graph_cache.py)
- [tests/python/pytorch/graphbolt/impl/test_in_subgraph_sampler.py](tests/python/pytorch/graphbolt/impl/test_in_subgraph_sampler.py)
- [tests/python/pytorch/graphbolt/impl/test_negative_sampler.py](tests/python/pytorch/graphbolt/impl/test_negative_sampler.py)
- [tests/python/pytorch/graphbolt/impl/test_neighbor_sampler.py](tests/python/pytorch/graphbolt/impl/test_neighbor_sampler.py)
- [tests/python/pytorch/graphbolt/test_dataloader.py](tests/python/pytorch/graphbolt/test_dataloader.py)
- [tests/python/pytorch/graphbolt/test_feature_fetcher.py](tests/python/pytorch/graphbolt/test_feature_fetcher.py)
- [tests/python/pytorch/graphbolt/test_subgraph_sampler.py](tests/python/pytorch/graphbolt/test_subgraph_sampler.py)

</details>



GraphBolt is DGL's high-performance graph sampling and data loading system designed to accelerate graph neural network (GNN) training and inference. It provides efficient techniques for sampling subgraphs from large graphs and loading their associated features with optimizations for both CPU and GPU environments.

## Purpose and Scope

This document describes GraphBolt's architecture, key components, and optimization techniques. GraphBolt is specifically designed to address performance bottlenecks in graph sampling and data loading, which are often the main computational bottlenecks in GNN training pipelines.

For information about the overall DGL framework, see the [Overview](#1). For details on core DGL data structures like DGLGraph, see [DGLGraph](#2.1). For distributed processing capabilities, see [Distributed Processing](#4).

## System Architecture

GraphBolt consists of several integrated components that work together to provide an optimized sampling and data loading pipeline:

```mermaid
graph TD
    subgraph "Core Components"
        FCSC["FusedCSCSamplingGraph<br>(Graph Structure)"]
        NS["NeighborSampler<br>(Graph Sampling)"]
        FF["FeatureFetcher<br>(Feature Management)"]
        DL["DataLoader<br>(Pipeline Management)"]
        IS["ItemSampler<br>(Minibatch Generation)"]
        ISG["InSubgraphSampler<br>(Induced Subgraphs)"]
        NegS["NegativeSampler<br>(Link Prediction)"]
    end
    
    subgraph "Optimization Components"
        GPU["GPU Acceleration"]
        UVA["Unified Virtual Addressing"]
        Async["Asynchronous Operations"]
        Coop["Cooperative Minibatching"]
        Pin["Memory Pinning"]
    end
    
    subgraph "Memory Management"
        GC["GPU Graph Cache"]
        FC["Feature Cache"]
    end
    
    FCSC --> NS
    FCSC --> ISG
    IS --> NS
    IS --> ISG
    IS --> NegS
    NS --> FF
    ISG --> FF
    NegS --> FF
    FF --> DL
    
    NS --> GPU
    NS --> UVA
    NS --> Async
    NS --> Coop
    FF --> UVA
    FF --> Async
    FF --> Coop
    DL --> Async
    
    FCSC --> GC
    FF --> FC
```

Sources: [python/dgl/graphbolt/impl/fused_csc_sampling_graph.py](). [python/dgl/graphbolt/impl/neighbor_sampler.py](). [python/dgl/graphbolt/feature_fetcher.py](). [python/dgl/graphbolt/dataloader.py](). [graphbolt/src/cuda/extension/gpu_graph_cache.cu]()

## Data Flow Pipeline

GraphBolt's data flow pipeline is designed for efficient processing of graph data with minimal overhead:

```mermaid
flowchart LR
    subgraph "Input"
        Graph["Graph Structure<br>(FusedCSCSamplingGraph)"]
        Seeds["Seed Nodes/Edges<br>(ItemSet)"]
        FS["Feature Store"]
    end
    
    subgraph "Sampling & Processing"
        IS["ItemSampler"]
        NS["NeighborSampler"]
        Neg["NegativeSampler"]
        InSub["InSubgraphSampler"]
    end
    
    subgraph "Feature Loading & Optimization"
        FF["FeatureFetcher"]
        DL["DataLoader<br>(Multiprocessing)"]
        Copy["Device Transfer<br>(CopyTo)"]
    end
    
    Graph --> NS
    Graph --> InSub
    Graph --> Neg
    Seeds --> IS
    IS --> NS
    IS --> InSub
    IS --> Neg
    
    NS --> FF
    InSub --> FF
    Neg --> FF
    
    FS --> FF
    FF --> DL
    DL --> Copy
```

Sources: [python/dgl/graphbolt/dataloader.py:78-191](). [python/dgl/graphbolt/impl/neighbor_sampler.py:640-743]()

## Core Data Structures

### FusedCSCSamplingGraph

The `FusedCSCSamplingGraph` is GraphBolt's primary graph data structure optimized for sampling operations. It represents graphs in Compressed Sparse Column (CSC) format which is efficient for neighbor sampling.

Key features:
- Supports both homogeneous and heterogeneous graphs
- Provides efficient graph sampling operations
- Stores node and edge attributes
- Optimized memory layout for sampling operations
- GPU acceleration capabilities

```mermaid
classDiagram
    class FusedCSCSamplingGraph {
        +csc_indptr: torch.tensor
        +indices: torch.tensor
        +node_type_offset: torch.tensor
        +type_per_edge: torch.tensor
        +node_type_to_id: Dict
        +edge_type_to_id: Dict
        +node_attributes: Dict
        +edge_attributes: Dict
        +in_subgraph()
        +sample_neighbors()
        +add_node_attribute()
        +add_edge_attribute()
    }
```

Sources: [python/dgl/graphbolt/impl/fused_csc_sampling_graph.py:54-871](). [graphbolt/include/graphbolt/fused_csc_sampling_graph.h:63-170]()

### Samplers 

GraphBolt provides various samplers for different graph sampling needs:

1. **NeighborSampler**: Samples neighbors of seed nodes with configurable fan-out
2. **LayerNeighborSampler**: Specialized neighbor sampler that manages layer dependencies
3. **InSubgraphSampler**: Samples induced subgraphs from seed nodes
4. **NegativeSampler**: Generates negative samples for link prediction tasks

```mermaid
classDiagram
    class SubgraphSampler {
        +sampling_stages()
        #_preprocess()
        #_postprocess()
    }
    
    class NeighborSampler {
        +fanouts: List
        +replace: bool
        +prob_name: str
        +deduplicate: bool
    }
    
    class LayerNeighborSampler {
        +layer_dependency: bool
    }
    
    class InSubgraphSampler {
    }
    
    class NegativeSampler {
        +negative_ratio: int
    }
    
    SubgraphSampler <|-- NeighborSampler
    SubgraphSampler <|-- InSubgraphSampler
    NeighborSampler <|-- LayerNeighborSampler
```

Sources: [python/dgl/graphbolt/subgraph_sampler.py:101-168](). [python/dgl/graphbolt/impl/neighbor_sampler.py:783-832](). [python/dgl/graphbolt/impl/in_subgraph_sampler.py:15-32](). [python/dgl/graphbolt/negative_sampler.py:14-37]()

## Sampling Process

The sampling process in GraphBolt involves generating subgraphs from a larger graph based on defined sampling strategies:

```mermaid
flowchart TD
    subgraph "Input"
        seeds["Seed Nodes"]
        fanouts["Fanouts per Layer"]
    end
    
    subgraph "NeighborSampler Process"
        subgraph "For each layer"
            sample["Sample Per Layer<br>(SamplePerLayer)"]
            compact["Compact Per Layer<br>(CompactPerLayer)"]
        end
    end
    
    subgraph "Output"
        subgraph["SampledSubgraph"]
        input_nodes["Input Nodes"]
    end
    
    seeds --> sample
    fanouts --> sample
    sample --> compact
    compact --> sample
    compact --> subgraph
    compact --> input_nodes
```

Sources: [python/dgl/graphbolt/impl/neighbor_sampler.py:256-456](). [python/dgl/graphbolt/impl/neighbor_sampler.py:744-779]()

## Feature Management

GraphBolt's feature management system efficiently loads node and edge features for sampled subgraphs:

```mermaid
flowchart TD
    subgraph "Input"
        fs["Feature Store"]
        minibatch["Minibatch with<br>Sampled Subgraphs"]
    end
    
    subgraph "FeatureFetcher"
        extract["Extract Node/Edge IDs"]
        fetch["Fetch Features<br>(Possibly Asynchronous)"]
        organize["Organize into Minibatch"]
    end
    
    subgraph "Output"
        mb["Minibatch with<br>Features"]
    end
    
    minibatch --> extract
    fs --> fetch
    extract --> fetch
    fetch --> organize
    organize --> mb
```

Sources: [python/dgl/graphbolt/feature_fetcher.py:49-100](). [python/dgl/graphbolt/feature_fetcher.py:215-252]()

## Performance Optimizations

GraphBolt includes several performance optimization techniques:

### GPU Acceleration

GraphBolt leverages GPU acceleration for graph sampling operations and feature fetching. Key optimization techniques include:

1. **GPU Graph Cache**: Caches frequently accessed parts of the graph in GPU memory
2. **CUDA-accelerated sampling**: Implements sampling algorithms directly in CUDA
3. **Asynchronous operations**: Uses CUDA streams for concurrent execution

Sources: [graphbolt/src/cuda/neighbor_sampler.cu:76-108](). [graphbolt/src/cuda/extension/gpu_graph_cache.cu]()

### Memory Management

Efficient memory management is crucial for handling large graphs:

1. **Unified Virtual Addressing (UVA)**: Allows GPU to directly access pinned CPU memory
2. **Memory pinning**: Pins CPU memory for efficient transfer to GPU
3. **Feature caching**: Intelligently caches frequently accessed features

Sources: [python/dgl/graphbolt/impl/neighbor_sampler.py:272-311](). [python/dgl/graphbolt/dataloader.py:93-105]()

### Pipeline Optimizations

GraphBolt optimizes the entire data loading pipeline:

1. **Multiprocessing**: Distributes work across multiple processes
2. **Cooperative minibatching**: Efficiently shares work across GPUs in multi-GPU settings
3. **Asynchronous execution**: Overlaps computation and data movement
4. **Prefetching**: Loads data ahead of time to hide I/O latency

```mermaid
flowchart LR
    subgraph "Pre-FeatureFetcher<br>(Worker Processes)"
        IS["ItemSampler"]
        NS["NeighborSampler"]
    end
    
    subgraph "Post-FeatureFetcher<br>(Main Process)"
        FF["FeatureFetcher"]
        PT["Prefetch"]
        CP["CopyTo Device"]
    end
    
    IS --> NS
    NS --> FF
    FF --> PT
    PT --> CP
```

Sources: [python/dgl/graphbolt/dataloader.py:115-169](). [python/dgl/graphbolt/dataloader.py:78-113]()

## Working with Heterogeneous Graphs

GraphBolt provides comprehensive support for heterogeneous graphs:

1. **Node types and edge types**: Efficiently represents and processes different types
2. **Type-specific sampling**: Applies different sampling strategies per edge type
3. **Heterogeneous features**: Manages features for different node and edge types

```mermaid
graph TD
    subgraph "Heterogeneous Graph Representation"
        indptr["CSC indptr"]
        indices["indices"]
        node_type_offset["node_type_offset<br>(Type Boundaries)"]
        type_per_edge["type_per_edge<br>(Edge Type IDs)"]
        node_type_to_id["node_type_to_id<br>(Type Name → ID Map)"]
        edge_type_to_id["edge_type_to_id<br>(Type Name → ID Map)"]
    end
    
    subgraph "Heterogeneous Sampling"
        hetero_seeds["HeteroItemSet<br>(Seeds by Node Type)"]
        convert["Convert to<br>Homogeneous IDs"]
        sample["Sample in<br>Homogeneous Space"]
        revert["Revert to<br>Heterogeneous Structure"]
    end
    
    hetero_seeds --> convert
    convert --> sample
    sample --> revert
    node_type_offset --> convert
    node_type_offset --> revert
    type_per_edge --> sample
```

Sources: [python/dgl/graphbolt/impl/fused_csc_sampling_graph.py:571-602](). [python/dgl/graphbolt/impl/neighbor_sampler.py:654-665]()

## DataLoader and Multiprocessing

GraphBolt's `DataLoader` manages the data loading pipeline with multiprocessing capabilities:

```mermaid
flowchart TD
    subgraph "DataLoader"
        MP["Multiprocessing Wrapper"]
        Prefetch["Prefetch Buffer"]
        MaxUVA["Max UVA Threads<br>Configuration"]
    end
    
    subgraph "Process Distribution"
        WID["Worker ID Assignment"]
        CopyTo["Device Transfer<br>(Non-blocking)"]
    end
    
    subgraph "Pipeline Optimization"
        Cut["Cut at FeatureFetcher"]
        Thread["Separate Thread<br>for Prefetch"]
    end
    
    MP --> WID
    Prefetch --> Thread
    MaxUVA --> NS["Neighbor Sampling"]
    MaxUVA --> FF["Feature Fetching"]
    Cut --> MP
    Thread --> CopyTo
```

Sources: [python/dgl/graphbolt/dataloader.py:78-113](). [python/dgl/graphbolt/dataloader.py:125-189]()

## Integration with DGL Ecosystem

GraphBolt integrates with the broader DGL ecosystem:

```mermaid
flowchart TD
    subgraph "DGL Core"
        DGLGraph["DGLGraph"]
        BuiltInDS["Built-in Datasets"]
    end
    
    subgraph "GraphBolt"
        FCSC["FusedCSCSamplingGraph"]
        Samplers["Samplers"]
        DataPipe["Data Pipeline"]
    end
    
    subgraph "Neural Network Modules"
        GNN["GNN Layers"]
        Models["Model Implementation"]
    end
    
    DGLGraph -->|"from_dglgraph()| FCSC
    BuiltInDS -->|"load_from()"| FCSC
    FCSC --> Samplers
    Samplers --> DataPipe
    DataPipe --> GNN
    GNN --> Models
```

Sources: [python/dgl/graphbolt/impl/fused_csc_sampling_graph.py:21-22]()

## Conclusion

GraphBolt provides a high-performance system for graph sampling and data loading, addressing critical performance bottlenecks in GNN training. Its architecture optimizes the entire pipeline from graph storage to device transfer, with particular focus on GPU acceleration, memory efficiency, and parallel processing.

The system is designed to handle both homogeneous and heterogeneous graphs at scale, making it suitable for a wide range of graph learning applications, from small graphs that fit in memory to large graphs that require distributed processing.

---

