<!-- source: DeepWiki mcp.deepwiki.com · repo dmlc/dgl · page 6 Example Applications · fetched 2026-11-19 -->

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/core/rgcn/README.md](examples/core/rgcn/README.md)
- [examples/core/rgcn/hetero_rgcn.py](examples/core/rgcn/hetero_rgcn.py)
- [examples/graphbolt/disk_based_feature/node_classification.py](examples/graphbolt/disk_based_feature/node_classification.py)
- [examples/graphbolt/node_classification.py](examples/graphbolt/node_classification.py)
- [examples/graphbolt/pyg/hetero/node_classification.py](examples/graphbolt/pyg/hetero/node_classification.py)
- [examples/graphbolt/pyg/labor/load_dataset.py](examples/graphbolt/pyg/labor/load_dataset.py)
- [examples/graphbolt/pyg/labor/node_classification.py](examples/graphbolt/pyg/labor/node_classification.py)
- [examples/graphbolt/pyg/multigpu/node_classification.py](examples/graphbolt/pyg/multigpu/node_classification.py)
- [examples/graphbolt/pyg/node_classification_advanced.py](examples/graphbolt/pyg/node_classification_advanced.py)
- [examples/graphbolt/rgcn/hetero_rgcn.py](examples/graphbolt/rgcn/hetero_rgcn.py)
- [examples/multigpu/graphbolt/node_classification.py](examples/multigpu/graphbolt/node_classification.py)

</details>



This page documents the key example applications provided in the DGL codebase. These examples serve as practical implementations of graph neural networks for various tasks, demonstrating how to utilize DGL's features and components in real-world scenarios. The examples showcase different frameworks (DGL Core, GraphBolt, PyTorch Geometric), hardware configurations, and graph types to help users understand how to apply graph learning to their own problems.

For information about the neural network modules used in these examples, see [Neural Network Modules](#5).

## Overview of Example Applications

DGL provides a comprehensive collection of example applications focusing primarily on node classification tasks, with implementations that demonstrate different aspects of graph learning:

- Basic node classification using various frameworks (DGL Core, GraphBolt, PyTorch Geometric)
- Multi-GPU training approaches for scaling to large graphs
- Heterogeneous graph processing for multi-type graphs
- Performance optimization techniques (disk-based features, caching strategies)

```mermaid
flowchart TD
    subgraph "Example Applications in DGL"
        NC["Node Classification Examples"]
        HG["Heterogeneous Graph Examples"]
        MG["Multi-GPU Examples"]
        PO["Performance Optimization Examples"]
    end
    
    subgraph "Frameworks"
        DGLCore["DGL Core"]
        GraphBolt["GraphBolt"]
        PyG["PyTorch Geometric"]
    end
    
    NC --> BasicGB["Basic GraphBolt\nExample"]
    NC --> PyGInt["PyG Integration\nExamples"]
    NC --> DBFS["Disk-Based\nFeature Storage"]
    
    HG --> RGCN["Relational GCN\n(R-GCN)"]
    HG --> HetPyG["Heterogeneous\nPyG Examples"]
    
    MG --> DDPGB["DDP with\nGraphBolt"]
    MG --> MPyG["Multi-GPU PyG"]
    
    PO --> DBFS
    PO --> Caching["Feature\nCaching"]
    
    BasicGB --> GraphBolt
    DBFS --> GraphBolt
    DDPGB --> GraphBolt
    RGCN --> DGLCore
    RGCN --> GraphBolt
    PyGInt --> GraphBolt
    PyGInt --> PyG
    HetPyG --> GraphBolt
    HetPyG --> PyG
    MPyG --> GraphBolt
    MPyG --> PyG
    Caching --> GraphBolt
```

Sources:
- [examples/graphbolt/node_classification.py]()
- [examples/multigpu/graphbolt/node_classification.py]()
- [examples/graphbolt/pyg/node_classification_advanced.py]()
- [examples/graphbolt/disk_based_feature/node_classification.py]()
- [examples/core/rgcn/hetero_rgcn.py]()
- [examples/graphbolt/rgcn/hetero_rgcn.py]()
- [examples/graphbolt/pyg/hetero/node_classification.py]()

## Node Classification Examples

Node classification is a fundamental task in graph learning where the goal is to predict the labels of nodes in a graph. DGL provides several implementations showcasing different approaches to node classification.

### Basic Node Classification with GraphBolt

The basic node classification example demonstrates how to use GraphBolt's efficient data loading capabilities to train a GraphSAGE model on various datasets.

```mermaid
flowchart TD
    subgraph "Basic Node Classification Pipeline"
        Load["BuiltinDataset.load()"]
        Datapipe["Create DataPipe"]
        Train["Train Loop"]
        Eval["Evaluate"]
        Infer["Layerwise Inference"]
        
        Load --> |"graph, features,\ntrain_set, valid_set"| Datapipe
        Datapipe --> |"minibatches"| Train
        Train --> |"trained model"| Eval
        Eval --> |"validated model"| Infer
    end
    
    subgraph "DataPipe Components"
        IS["ItemSampler"]
        NS["NeighborSampler"]
        FF["FeatureFetcher"]
        CT["CopyTo"]
        
        IS --> NS
        NS --> FF
        FF --> CT
    end
    
    Datapipe -.- IS
```

Sources:
- [examples/graphbolt/node_classification.py:52-165]()
- [examples/graphbolt/node_classification.py:227-252]()

Key components of this example include:

1. **Dataset Loading**: Uses `gb.BuiltinDataset` to load graph datasets like ogbn-products or ogbn-arxiv.
2. **DataLoader Creation**:
   - `ItemSampler` for mini-batch sampling
   - `sample_neighbor` for neighborhood sampling
   - `fetch_feature` for retrieving node features
3. **Model Definition**: Implements a simple GraphSAGE model with multiple layers
4. **Training Loop**: Standard PyTorch training with loss computation and backpropagation
5. **Evaluation and Inference**: Includes layerwise inference for full-graph evaluation

This example serves as a foundation for more complex applications, demonstrating the basic pattern of graph neural network training with GraphBolt.

### Multi-GPU Node Classification

For scaling to larger graphs, DGL provides examples using distributed data-parallel training (DDP) to leverage multiple GPUs.

```mermaid
flowchart TD
    subgraph "Multi-GPU Node Classification"
        Init["Initialize Process Group"]
        DSMod["Create Distributed Model"]
        DGDL["Create Distributed DataLoader"]
        DTrain["Distributed Training"]
        Sync["Synchronize Results"]
        
        Init --> DSMod
        Init --> DGDL
        DSMod --> DTrain
        DGDL --> DTrain
        DTrain --> Sync
    end
    
    subgraph "DDP Components"
        DIS["DistributedItemSampler"]
        JCM["Join Context Manager"]
        DDPMod["DistributedDataParallel"]
        WR["weighted_reduce()"]
        
        DIS --> JCM
        DDPMod --> WR
    end
    
    DGDL -.- DIS
    DTrain -.- JCM
    DSMod -.- DDPMod
    Sync -.- WR
```

Sources:
- [examples/multigpu/graphbolt/node_classification.py:86-148]()
- [examples/multigpu/graphbolt/node_classification.py:153-167]()
- [examples/multigpu/graphbolt/node_classification.py:275-338]()

The multi-GPU example extends the basic node classification to distributed settings:

1. **Process Initialization**: Uses `torch.distributed` to initialize multi-GPU processing
2. **Distributed Data Loading**:
   - Replaces `ItemSampler` with `DistributedItemSampler` to distribute data across GPUs
   - Handles the "uneven inputs" problem using either `drop_uneven_inputs` or Join Context Manager
3. **Model Distribution**: Wraps the model with `DistributedDataParallel`
4. **Result Aggregation**: Uses `weighted_reduce` to collect and aggregate results from all GPUs

This approach enables efficient scaling to large graphs by distributing both computation and memory requirements across multiple GPUs.

### PyTorch Geometric Integration

DGL provides examples that demonstrate integration with PyTorch Geometric (PyG), showcasing interoperability between the frameworks.

```mermaid
flowchart TD
    subgraph "DGL and PyG Integration"
        GB["GraphBolt"]
        PyG["PyTorch Geometric"]
        
        GB --> |"Efficient Data Loading"| DL["DataLoader"]
        DL --> |"sampled_subgraphs"| Convert["to_pyg()"]
        Convert --> |"edge_index, size"| PyGLayer["PyG Layers\n(SAGEConv)"]
        PyGLayer --> |"node embeddings"| Output["Output Predictions"]
    end
    
    subgraph "Integration Functions"
        ToPyG["SubgraphImpl.to_pyg()"]
        SAGE["SAGEConv (PyG)"]
        
        ToPyG --> SAGE
    end
    
    Convert -.- ToPyG
    PyGLayer -.- SAGE
```

Sources:
- [examples/graphbolt/pyg/node_classification_advanced.py:97-111]()
- [examples/graphbolt/pyg/labor/node_classification.py:56-66]()

This integration allows users to:

1. **Leverage GraphBolt's Efficiency**: Use GraphBolt's optimized data loading and sampling capabilities
2. **Utilize PyG's GNN Implementations**: Apply PyG's diverse GNN layer implementations
3. **Convert Between Formats**: Transform GraphBolt sampled subgraphs to PyG format using the `to_pyg()` method
4. **Combine Best Practices**: Incorporate techniques from both frameworks

The example demonstrates a hybrid approach where GraphBolt handles the data management aspects, and PyG provides the GNN layers and training components.

### Disk-Based Feature Storage

For very large graphs where node features cannot fit in memory, DGL provides examples using disk-based feature storage.

```mermaid
flowchart TD
    subgraph "Disk-Based Feature Example"
        Dataset["Load Dataset with\nDisk-Based Features"]
        CPUCache["CPU Feature Cache"]
        GPUCache["GPU Feature Cache"]
        Sampler["Neighbor Sampling"]
        FFetch["Feature Fetching"]
        Train["Training Loop"]
        
        Dataset --> |"graph structure"| Sampler
        Dataset --> |"feature pointers"| CPUCache
        CPUCache --> |"cached features"| GPUCache
        Sampler --> |"node IDs"| FFetch
        GPUCache --> |"features"| FFetch
        FFetch --> Train
    end
    
    subgraph "Cache Components"
        DBF["DiskBasedFeature"]
        CPUCF["cpu_cached_feature()"]
        GPUCF["gpu_cached_feature()"]
        
        DBF --> CPUCF
        CPUCF --> GPUCF
    end
    
    Dataset -.- DBF
    CPUCache -.- CPUCF
    GPUCache -.- GPUCF
```

Sources:
- [examples/graphbolt/disk_based_feature/node_classification.py:415-428]()
- [examples/graphbolt/disk_based_feature/node_classification.py:459-486]()
- [examples/graphbolt/pyg/labor/node_classification.py:480-501]()

Key components of disk-based feature processing:

1. **Feature Configuration**: Modifies the dataset's YAML metadata to set `in_memory: False`
2. **CPU Cache Layer**:
   - Implements cache replacement policies (LRU, FIFO, etc.)
   - Reduces disk I/O by caching frequently accessed features
3. **GPU Cache Layer**:
   - Further caches features on GPU for faster access
   - Monitors cache miss rates for performance tuning
4. **Asynchronous Processing**: Enables overlapping compute and I/O operations

This approach allows processing graphs with features that would otherwise exceed available RAM, making it possible to work with extremely large datasets.

## Heterogeneous Graph Applications

Heterogeneous graphs contain multiple types of nodes and edges, representing complex real-world relationships. DGL provides examples specifically designed for such graphs.

### Relational GCN (R-GCN) for Heterogeneous Graphs

R-GCN extends graph convolutional networks to heterogeneous graphs by using relation-specific transformations.

```mermaid
flowchart TD
    subgraph "R-GCN Architecture"
        Input["Input Features"]
        RelLayer1["RelGraphConvLayer 1"]
        RelLayer2["RelGraphConvLayer 2"]
        Output["Output (Node Classes)"]
        
        Input --> RelLayer1
        RelLayer1 --> RelLayer2
        RelLayer2 --> Output
    end
    
    subgraph "RelGraphConvLayer Components"
        HetConv["HeteroGraphConv"]
        RelW["Relation-specific\nWeights"]
        LoopW["Loop Weights\n(by node type)"]
        Conv["Message Passing\nAggregation"]
        
        RelW --> HetConv
        HetConv --> Conv
        Conv --> LoopW
    end
    
    RelLayer1 -.- HetConv
```

Sources:
- [examples/core/rgcn/hetero_rgcn.py:181-308]()
- [examples/graphbolt/rgcn/hetero_rgcn.py:230-356]()

The R-GCN implementation includes:

1. **Relation-Specific Transformations**: Separate weight matrices for each edge type
2. **Node Type-Specific Processing**: Distinct transformation for each node type
3. **Message Aggregation**: Collects and combines messages from all neighbor types
4. **Loop Weight Application**: Additional transformation for self-connections
5. **Heterogeneous Embeddings**: Support for generating embeddings for different node types

Both the core DGL implementation and the GraphBolt implementation are provided, with GraphBolt offering enhanced data loading capabilities for large heterogeneous graphs.

### PyG-Based Heterogeneous Graph Processing

DGL also provides examples integrating PyTorch Geometric with heterogeneous graph processing.

```mermaid
flowchart TD
    subgraph "Heterogeneous PyG Example"
        HGraph["Heterogeneous Graph"]
        HF["Heterogeneous\nFeatures"]
        HSAM["Heterogeneous\nSampling"]
        RCONV["RelGraphConvLayer\nPyG Implementation"]
        ETY["Entity Classification"]
        
        HGraph --> HSAM
        HF --> |"node type\nfeatures"| RCONV
        HSAM --> |"sampled_subgraphs"| RCONV
        RCONV --> ETY
    end
    
    subgraph "PyG Components"
        SC["SimpleConv"]
        ETYPE["Edge Types\nProcessing"]
        NTYPE["Node Types\nProcessing"]
        
        ETYPE --> SC
        SC --> NTYPE
    end
    
    RCONV -.- SC
```

Sources:
- [examples/graphbolt/pyg/hetero/node_classification.py:81-159]()
- [examples/graphbolt/pyg/hetero/node_classification.py:162-182]()

Key components of the PyG-based heterogeneous implementation:

1. **Simplified Convolution**: Uses PyG's `SimpleConv` for message passing
2. **Edge Type Processing**: Handles different edge types with separate convolutions
3. **Node Feature Management**: Organizes features by node type
4. **Type Conversion**: Transforms between DGL/GraphBolt and PyG formats
5. **Entity Classification**: Model for predicting node classes in heterogeneous graphs

This approach leverages PyG's efficient implementations while benefiting from GraphBolt's data handling capabilities for heterogeneous graphs.

## Performance Considerations and Benchmarks

The example applications incorporate various optimizations to enhance performance:

### Feature Caching Strategies

```mermaid
flowchart TD
    subgraph "Feature Caching Hierarchy"
        Disk["Disk Storage"]
        CPUC["CPU Cache"]
        GPUC["GPU Cache"]
        Compute["Computation"]
        
        Disk --> |"slow:\ndisk read"| CPUC
        CPUC --> |"medium:\nPCIe transfer"| GPUC
        GPUC --> |"fast:\nGPU memory access"| Compute
    end
    
    subgraph "Cache Policies"
        LRU["LRU Policy"]
        FIFO["FIFO Policy"]
        S3["S3-FIFO Policy"]
        SIEVE["Sieve Policy"]
        CLOCK["Clock Policy"]
        
        LRU --> CPUC
        FIFO --> CPUC
        S3 --> CPUC
        SIEVE --> CPUC
        CLOCK --> CPUC
    end
```

Sources:
- [examples/graphbolt/disk_based_feature/node_classification.py:459-486]()
- [examples/graphbolt/pyg/labor/node_classification.py:480-501]()

The examples demonstrate several feature caching strategies:

| Strategy | Description | Implementation |
|----------|-------------|----------------|
| CPU Feature Caching | Caches features in RAM using configurable replacement policies | `gb.cpu_cached_feature()` |
| GPU Feature Caching | Further caches features in GPU memory for faster access | `gb.gpu_cached_feature()` |
| Replacement Policies | Various algorithms for deciding which features to keep in cache | `s3-fifo`, `lru`, `clock`, `sieve` |
| Memory Pinning | Pins memory to enable asynchronous data transfer | `pin_memory_()` |
| Overlapped Execution | Fetches data while performing computation | `overlap_fetch=True` |

### Sampling Optimizations

```mermaid
flowchart TD
    subgraph "Sampling Optimizations"
        LS["Layer-wise\nSampling"]
        LD["Layer\nDependency"]
        BD["Batch\nDependency"]
        CM["Cooperative\nMinibatching"]
        GC["GPU Graph\nCaching"]
        
        LS --> |"reduces\nsampling overhead"| Performance["Performance\nImprovement"]
        LD --> |"reduces feature\naccess count"| Performance
        BD --> |"improves temporal\nlocality"| Performance
        CM --> |"enables\nbetter parallelism"| Performance
        GC --> |"accelerates\nneighbor access"| Performance
    end
```

Sources:
- [examples/graphbolt/disk_based_feature/node_classification.py:102-116]()
- [examples/graphbolt/pyg/labor/node_classification.py:129-136]()
- [examples/graphbolt/pyg/multigpu/node_classification.py:157-176]()

The examples showcase several sampling optimizations:

| Optimization | Description | Parameter |
|--------------|-------------|-----------|
| Layer Dependency | Correlates neighborhoods across layers to reduce unique node count | `layer_dependency=True` |
| Batch Dependency | Correlates neighborhoods across minibatches for better locality | `batch_dependency=n` |
| Cooperative Minibatching | Enables better parallelism across batch processing | `cooperative=True` |
| GPU Graph Caching | Caches frequently accessed neighborhoods on GPU | `num_gpu_cached_edges`, `gpu_cache_threshold` |
| Asynchronous Processing | Overlaps data movement and computation | `asynchronous=True` |

### Supported Datasets

The examples work with a variety of graph datasets:

| Dataset Type | Examples | Description |
|--------------|----------|-------------|
| OGB Node Property Prediction | ogbn-arxiv, ogbn-products, ogbn-papers100M | Academic citation and product networks |
| OGB Large-Scale Challenge | ogb-lsc-mag240m | Massive academic graph with 240M nodes |
| Inductive Graph Benchmark | igb-hom-tiny/small/medium/large | Homogeneous benchmark graphs of various sizes |
| Heterogeneous Graphs | ogbn-mag, igb-het-tiny/small/medium | Multi-type graphs for heterogeneous graph learning |
| Social Networks | reddit, flickr | User interaction networks |
| Review Networks | yelp | Business review graph |

## Getting Started with Examples

To run any of the example applications, follow these general steps:

1. Ensure DGL and its dependencies are properly installed
2. Navigate to the example directory
3. Run the example script with appropriate arguments

For example, to run the basic node classification example:

```bash
python examples/graphbolt/node_classification.py --dataset ogbn-products --mode pinned-cuda
```

Most examples support common command-line arguments:

| Argument | Description | Example Values |
|----------|-------------|----------------|
| `--dataset` | Dataset to use | ogbn-products, ogbn-arxiv |
| `--mode` | Storage and compute device configuration | cpu-cpu, pinned-cuda, cuda-cuda |
| `--fanout` | Neighbor sampling fan-out parameters | 10,10,10 |
| `--batch-size` | Mini-batch size | 1024, 4096 |
| `--lr` | Learning rate | 0.001, 0.003 |
| `--epochs` | Number of training epochs | 10, 100 |

Detailed documentation for each example is available in the code comments and README files within the respective example directories.

---

