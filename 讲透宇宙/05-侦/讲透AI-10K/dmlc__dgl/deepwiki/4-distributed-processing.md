<!-- source: DeepWiki mcp.deepwiki.com · repo dmlc/dgl · page 4 Distributed Processing · fetched 2026-11-19 -->

# Distributed Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/dgl/distributed/__init__.py](python/dgl/distributed/__init__.py)
- [python/dgl/distributed/dist_context.py](python/dgl/distributed/dist_context.py)
- [python/dgl/distributed/dist_dataloader.py](python/dgl/distributed/dist_dataloader.py)
- [python/dgl/distributed/dist_graph.py](python/dgl/distributed/dist_graph.py)
- [python/dgl/distributed/dist_tensor.py](python/dgl/distributed/dist_tensor.py)
- [python/dgl/distributed/graph_partition_book.py](python/dgl/distributed/graph_partition_book.py)
- [python/dgl/distributed/graph_services.py](python/dgl/distributed/graph_services.py)
- [python/dgl/distributed/kvstore.py](python/dgl/distributed/kvstore.py)
- [python/dgl/distributed/partition.py](python/dgl/distributed/partition.py)
- [python/dgl/distributed/rpc.py](python/dgl/distributed/rpc.py)
- [python/dgl/distributed/rpc_client.py](python/dgl/distributed/rpc_client.py)
- [python/dgl/distributed/rpc_server.py](python/dgl/distributed/rpc_server.py)
- [python/dgl/distributed/standalone_kvstore.py](python/dgl/distributed/standalone_kvstore.py)
- [src/rpc/rpc.cc](src/rpc/rpc.cc)
- [src/rpc/rpc.h](src/rpc/rpc.h)
- [tests/distributed/test_dist_graph_store.py](tests/distributed/test_dist_graph_store.py)
- [tests/distributed/test_distributed_sampling.py](tests/distributed/test_distributed_sampling.py)
- [tests/distributed/test_mp_dataloader.py](tests/distributed/test_mp_dataloader.py)
- [tests/distributed/test_new_kvstore.py](tests/distributed/test_new_kvstore.py)
- [tests/distributed/test_partition.py](tests/distributed/test_partition.py)
- [tests/distributed/test_rpc.py](tests/distributed/test_rpc.py)

</details>



This page documents DGL's distributed processing system, which enables training graph neural networks on large graphs that can't fit on a single machine by partitioning graphs across multiple machines. For basic graph concepts, see [Overview](#1), and for single-machine optimizations, see [GraphBolt](#3).

## Overview of Distributed Processing

DGL's distributed processing system partitions large graphs across multiple machines and provides APIs for distributed training that closely mimic those of a single-machine setting. The system has several key components:

1. **Graph Partitioning** - Divides a large graph into smaller parts
2. **Distributed Graph (DistGraph)** - Provides a unified view of the partitioned graph
3. **RPC System** - Enables communication between machines
4. **Distributed Sampling** - Allows efficient neighbor sampling across partitions
5. **Distributed Data Loading** - Provides parallel data loading from partitions

Sources: [python/dgl/distributed/__init__.py:1-31](), [python/dgl/distributed/dist_graph.py:648-776]()

## System Architecture

```mermaid
flowchart TD
    subgraph "Client Machine"
        DistGraph["DistGraph\n(Client View)"]
        DistTensor["DistTensor\n(Distributed Node/Edge Features)"]
        Sampler["Distributed Sampling"]
        DataLoader["DistDataLoader"]
        
        DistGraph --> Sampler
        DistGraph <--> DistTensor
        Sampler --> DataLoader
    end
    
    subgraph "Server Machines"
        Server1["DistGraphServer\n(Machine 1)"]
        Server2["DistGraphServer\n(Machine 2)"]
        Server3["DistGraphServer\n(Machine 3)"]
        
        subgraph "ServerComponents"
            KVStore["KVStore\n(Distributed Key-Value Store)"]
            PartitionBook["Partition Book\n(Mapping between global IDs and partitions)"]
            LocalGraph["Local Graph Partition"]
        end
        
        Server1 --- Server2
        Server2 --- Server3
        Server1 --- Server3
        
        Server1 --> ServerComponents
        Server2 --> ServerComponents
        Server3 --> ServerComponents
    end
    
    DistGraph <--"RPC"--> Server1
    DistGraph <--"RPC"--> Server2
    DistGraph <--"RPC"--> Server3
```

The distributed system uses a client-server architecture. The servers host partitioned graph data and serve requests from clients. Clients interact with servers via RPC calls to access graph data, perform sampling, and other operations. Both sides use the same partitioning logic to coordinate access.

Sources: [python/dgl/distributed/dist_graph.py:487-645](), [python/dgl/distributed/rpc.py:1-56]()

## Graph Partitioning

The first step in distributed training is to partition the graph. DGL's partitioning system divides a graph into multiple smaller parts that can be loaded on different machines.

```mermaid
flowchart TD
    g["Original Graph (g)"] --> partition["partition_graph()"]
    partition --> metadata["Partition Metadata\n(JSON)"]
    partition --> NodeMap["Node Mapping\n(nid -> partition_id)"]
    partition --> EdgeMap["Edge Mapping\n(eid -> partition_id)"]
    
    partition --> subgraph1["Partition 1\n- Graph Structure\n- Node Features\n- Edge Features"]
    partition --> subgraph2["Partition 2\n- Graph Structure\n- Node Features\n- Edge Features"]
    partition --> subgraph3["Partition N\n- Graph Structure\n- Node Features\n- Edge Features"]
    
    subgraph "Directory Structure"
        metadata
        dir1["part0/\n- graph.dgl\n- node_feats.dgl\n- edge_feats.dgl"]
        dir2["part1/\n- graph.dgl\n- node_feats.dgl\n- edge_feats.dgl"]
        dir3["partN/\n- graph.dgl\n- node_feats.dgl\n- edge_feats.dgl"]
    end
    
    subgraph1 --> dir1
    subgraph2 --> dir2
    subgraph3 --> dir3
```

### Partitioning Process

1. **Node Assignment**: Nodes are assigned to partitions using methods like Metis or random assignment
2. **HALO Node Creation**: To ensure proper message passing across partition boundaries, nodes from other partitions that are adjacent to local nodes are included as HALO nodes
3. **Feature Splitting**: Node and edge features are split according to partition assignments
4. **Storage**: Each partition's data is saved to disk for later loading by servers

Sources: [python/dgl/distributed/partition.py:817-952](), [python/dgl/distributed/partition.py:287-406]()

### Partition Book

Each partition has a partition book that manages the mapping between node/edge IDs in the global graph and their location in partitions:

```mermaid
flowchart LR
    subgraph "Partition Book"
        direction TB
        NodeIDMapping["Node ID Mapping\n(global_nid → part_id, local_nid)"]
        EdgeIDMapping["Edge ID Mapping\n(global_eid → part_id, local_eid)"]
        RangePartitionPolicy["Range Partition Policy"]
    end
    
    GlobalNID["Global Node ID"] --> NodeIDMapping
    GlobalEID["Global Edge ID"] --> EdgeIDMapping
    
    NodeIDMapping --> LocalNID["Local Node ID"]
    EdgeIDMapping --> LocalEID["Local Edge ID"]
    NodeIDMapping --> PartID["Partition ID"]
    EdgeIDMapping --> PartID
```

The partition book is critical for translating between global IDs (used by clients) and local IDs (used within partitions), enabling transparent access to the distributed graph.

Sources: [python/dgl/distributed/graph_partition_book.py:226-230](), [python/dgl/distributed/graph_partition_book.py:605-608]()

## DistGraph: Distributed Graph Interface

`DistGraph` provides a unified view of a partitioned graph, allowing clients to interact with it as if it were a single graph:

```mermaid
flowchart TD
    subgraph "DistGraph Client"
        Init["initialize()"] --> DG["DistGraph(graph_name)"]
        DG --> NodeData["g.ndata - Node Features"]
        DG --> EdgeData["g.edata - Edge Features"]
        DG --> GraphOps["Graph Operations\n- num_nodes()\n- num_edges()\n- in_degrees()\n- out_degrees()\n- find_edges()"]
    end
    
    subgraph "Servers"
        Server1["DistGraphServer 1"]
        Server2["DistGraphServer 2"]
        ServerN["DistGraphServer N"]
    end
    
    DG <--"RPC Calls"--> Server1
    DG <--"RPC Calls"--> Server2
    DG <--"RPC Calls"--> ServerN
```

### Operating Modes

`DistGraph` operates in two modes:

1. **Standalone Mode**: Uses a single partition for testing/debugging
2. **Distributed Mode**: Uses multiple partitions across machines for actual distributed training

### Key Components

- **Node/Edge Data Access**: Access node and edge features stored across partitions
- **Graph Queries**: Perform operations like finding edges, computing degrees, etc.
- **Partition Book**: Track mapping between global and local IDs

Sources: [python/dgl/distributed/dist_graph.py:648-776](), [python/dgl/distributed/dist_graph.py:282-345]()

## DistGraphServer

The `DistGraphServer` class manages partitioned graph data on the server side:

```mermaid
flowchart TD
    subgraph "DistGraphServer"
        LoadPartition["Load Partition Data"]
        CreateService["Create Graph Services"]
        SharedMem["Share Memory with Clients"]
        RPCService["Handle RPC Requests"]
        
        LoadPartition --> CreateService
        CreateService --> SharedMem
        SharedMem --> RPCService
    end
    
    LoadPartition <-- "partition_graph()" --> PartitionData["Partitioned Data on Disk"]
    RPCService <--> Client["DistGraph Client"]
```

The server loads a graph partition and associated features, then serves requests from clients through RPC calls. It can operate with multiple servers per machine for fault tolerance.

Sources: [python/dgl/distributed/dist_graph.py:488-645]()

## Distributed Tensor (DistTensor)

`DistTensor` provides a distributed tensor abstraction for storing and accessing node/edge features:

```mermaid
flowchart LR
    subgraph "DistTensor"
        Creation["DistTensor Creation"]
        IndexOps["Indexing Operations\n- tensor[idx]\n- tensor[idx] = val"]
        Metadata["Metadata Access\n- shape\n- dtype"]
    end
    
    Creation --> |"Partition Policy"| KVStore["Distributed KVStore"]
    IndexOps --> |"Pull/Push"| KVStore
```

Features:
- Sharded across machines based on partition policy
- Acts like a regular tensor with indexing operations
- Automatically routes requests to the appropriate partition

Sources: [python/dgl/distributed/dist_tensor.py:13-178]()

## Distributed Sampling

Distributed sampling allows extracting mini-batches from partitioned graphs for training:

```mermaid
flowchart TD
    subgraph "Client"
        SeedNodes["Seed Nodes (Global IDs)"]
        SampleAPI["sample_neighbors(g, nodes, fanout)"]
        SampledGraph["Sampled Subgraph"]
    end
    
    subgraph "Servers"
        SampleReq1["Sample Request to Server 1"]
        SampleReq2["Sample Request to Server 2"]
        SampleReqN["Sample Request to Server N"]
        
        LocalSample1["Local Sampling on Partition 1"]
        LocalSample2["Local Sampling on Partition 2"]
        LocalSampleN["Local Sampling on Partition N"]
    end
    
    SeedNodes --> SampleAPI
    SampleAPI --> SampleReq1
    SampleAPI --> SampleReq2
    SampleAPI --> SampleReqN
    
    SampleReq1 --> LocalSample1 --> Combine["Combine Results"]
    SampleReq2 --> LocalSample2 --> Combine
    SampleReqN --> LocalSampleN --> Combine
    
    Combine --> SampledGraph
```

The sampling process:

1. Client specifies nodes and fanout
2. Requests are sent to servers hosting relevant partitions
3. Each server performs local sampling
4. Results are combined into a single subgraph

Key sampling functions:
- `sample_neighbors`: Sample neighboring nodes
- `sample_etype_neighbors`: Sample neighboring nodes of specific edge types
- `in_subgraph`: Extract subgraph of incoming edges

Sources: [python/dgl/distributed/graph_services.py:1-56](), [python/dgl/distributed/graph_services.py:86-252]()

## Distributed DataLoaders

Distributed DataLoaders enable efficient parallel data loading in distributed training:

```mermaid
flowchart TD
    subgraph "Distributed DataLoaders"
        DistDataLoader["DistDataLoader"]
        NodeLoader["DistNodeDataLoader"]
        EdgeLoader["DistEdgeDataLoader"]
    end
    
    subgraph "Components"
        NodeCollator["NodeCollator"]
        EdgeCollator["EdgeCollator"]
        SamplerPool["Sampler Process Pool"]
    end
    
    subgraph "Usage"
        Dataset["Dataset (Node/Edge IDs)"] --> DistDataLoader
        SamplingFunc["Sampling Function"] --> DistDataLoader
        BatchSize["Batch Size"] --> DistDataLoader
        DistDataLoader --> MiniBatches["Mini-Batches for Training"]
    end
    
    NodeLoader --> NodeCollator
    EdgeLoader --> EdgeCollator
    NodeCollator --> SamplerPool
    EdgeCollator --> SamplerPool
```

Features:
- Uses worker processes from `initialize()`
- Parallel sampling and collation
- Similar interface to PyTorch's DataLoader

Sources: [python/dgl/distributed/dist_dataloader.py:23-106](), [python/dgl/distributed/dist_dataloader.py:447-493]()

## RPC System

DGL's RPC system enables communication between distributed components:

```mermaid
flowchart LR
    subgraph "RPC Components"
        Request["Request Classes"]
        Response["Response Classes"]
        SendRecv["Send/Receive Functions"]
        Service["Service Registration"]
    end
    
    subgraph "Communication"
        Client["Client Process"] -->|"send_request()"| Server["Server Process"]
        Server -->|"send_response()"| Client
    end
    
    Request --> |"Used by"| Client
    Response --> |"Used by"| Server
    SendRecv --> |"Used by"| Client
    SendRecv --> |"Used by"| Server
    Service --> |"Used by"| Server
```

Key components:
- Request/Response abstractions
- Service registration 
- Sender and receiver components for network communication

Sources: [python/dgl/distributed/rpc.py:37-56](), [python/dgl/distributed/rpc.py:56-106]()

## Distributed Initialization and Finalization

```mermaid
flowchart TD
    subgraph "Client Initialization"
        Initialize["dgl.distributed.initialize()"]
        Connect["Connect to Servers"]
        InitRPC["Initialize RPC"]
        InitKVStore["Initialize KVStore"]
    end
    
    subgraph "Server Initialization"
        StartServer["start_server()"]
        LoadGraph["Load Graph Partition"]
        InitService["Initialize Services"]
    end
    
    subgraph "Finalization"
        ExitClient["exit_client()"]
        ServerExit["Server Exit"]
    end
    
    Initialize --> Connect --> InitRPC --> InitKVStore
    StartServer --> LoadGraph --> InitService
    ExitClient --> ServerExit
```

The initialization process:
1. Clients call `initialize()` to connect to servers
2. Servers load partition data and start services
3. Clients can exit by calling `exit_client()`

Sources: [python/dgl/distributed/dist_context.py:38-56](), [python/dgl/distributed/rpc_server.py:11-43]()

## Usage Example

Here's a typical usage pattern for distributed training:

```python
# Initialize distributed components
dgl.distributed.initialize('ip_config.txt')

# Create distributed graph
g = dgl.distributed.DistGraph('graph_name')

# Define sampling function
def sample(seeds):
    seeds = th.LongTensor(seeds)
    frontier = dgl.distributed.sample_neighbors(g, seeds, fanout=10)
    return dgl.to_block(frontier, seeds)

# Create data loader
train_nids = th.LongTensor([...])  # Training nodes
dataloader = dgl.distributed.DistDataLoader(
    dataset=train_nids,
    batch_size=1000,
    collate_fn=sample,
    shuffle=True)

# Training loop
for epoch in range(num_epochs):
    for blocks in dataloader:
        input_features = g.ndata['features'][blocks[0].srcdata[dgl.NID]]
        labels = g.ndata['labels'][blocks[-1].dstdata[dgl.NID]]
        logits = model(blocks, input_features)
        loss = F.cross_entropy(logits, labels)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
```

Sources: [python/dgl/distributed/dist_graph.py:689-714]()

## Summary

DGL's distributed processing system allows scaling graph neural networks to large graphs by:

1. Partitioning graphs across multiple machines
2. Providing distributed versions of core DGL abstractions (graphs, tensors, sampling)
3. Enabling efficient communication between components through RPC
4. Supporting parallel data loading for distributed training

The system is designed to be easy to use, with an API that closely resembles single-machine DGL. This makes it straightforward to scale existing code to larger graphs with minimal changes.

Sources: [python/dgl/distributed/__init__.py:1-31]()

---

