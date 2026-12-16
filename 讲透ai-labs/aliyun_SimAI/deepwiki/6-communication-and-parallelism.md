<!-- source: DeepWiki mcp.deepwiki.com · repo aliyun/SimAI · page 6 Communication and Parallelism · fetched 2026-11-19 -->

# Communication and Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc](astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc)
- [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/common.h](astra-sim-alibabacloud/astra-sim/network_frontend/ns3/common.h)
- [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h](astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h)
- [astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h](astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h)
- [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc](astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc)
- [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h](astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h)
- [astra-sim-alibabacloud/astra-sim/system/topology/GeneralComplexTopology.cc](astra-sim-alibabacloud/astra-sim/system/topology/GeneralComplexTopology.cc)
- [astra-sim-alibabacloud/astra-sim/workload/Workload.cc](astra-sim-alibabacloud/astra-sim/workload/Workload.cc)

</details>



This document explains how SimAI implements distributed training and inference through parallel execution strategies and collective communication operations. It covers the parallelism policies (Tensor Parallel, Data Parallel, Pipeline Parallel, Expert Parallel), the collective communication primitives (AllReduce, AllGather, ReduceScatter, AlltoAll), and the underlying implementation using flow models that simulate NCCL-style communication patterns.

For details on the core simulation engine that coordinates these communication operations, see [Core Simulation Engine](#5). For network topology configuration that impacts communication performance, see [Network Topologies](#7). For workload specification that defines when communication occurs, see [Workload Specification](#8).

---

## Parallelism Strategy Overview

SimAI supports multiple parallelism strategies that can be combined to scale distributed training and inference across thousands of GPUs. Each strategy partitions the model, data, or computation in different ways, requiring different communication patterns.

### Supported Parallelism Types

The system defines parallelism types through the `GroupType` enumeration and manages them via `ParallelismPolicy` in the workload generator:

| Parallelism Type | Abbreviation | Purpose | Communication Pattern |
|------------------|--------------|---------|----------------------|
| Tensor Parallel | TP | Partitions individual tensor operations across GPUs | High-frequency, small messages within nodes |
| Data Parallel | DP | Replicates model, partitions data batches | Gradient synchronization (AllReduce) |
| Pipeline Parallel | PP | Partitions model layers across GPUs | Point-to-point activation/gradient passing |
| Expert Parallel | EP | Partitions MoE experts across GPUs | AlltoAll for expert routing |
| Data-Expert Parallel | DP_EP | Combines DP and EP for MoE models | Hybrid communication patterns |

Sources: [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h:42-49](), [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:94-119]()

### Group Formation

The `MockNcclGroup` class manages the formation of communication groups for each parallelism type. During initialization, it partitions the global set of GPUs into non-overlapping groups based on the provided topology dimensions:

```mermaid
graph TB
    subgraph Init["MockNcclGroup Initialization"]
        Input["Input Parameters:<br/>ngpus, gpus_per_node<br/>TP_size, DP_size<br/>PP_size, EP_size, DP_EP_size"]
        
        Validate["Validate Configuration:<br/>ngpus % gpus_per_node == 0<br/>TP × DP × PP == ngpus<br/>EP × DP_EP == DP"]
        
        FormTP["Form TP Groups<br/>AllGroups[idx] = GroupInfo"]
        FormDP["Form DP Groups<br/>AllGroups[idx] = GroupInfo"]
        FormEP["Form EP Groups<br/>AllGroups[idx] = GroupInfo"]
        FormDPEP["Form DP_EP Groups<br/>AllGroups[idx] = GroupInfo"]
        
        Index["GroupIndex map:<br/>(rank, type) → group_idx"]
    end
    
    Input --> Validate
    Validate --> FormTP
    FormTP --> FormDP
    FormDP --> FormEP
    FormEP --> FormDPEP
    FormDPEP --> Index
    
    style Init fill:#f9f9f9
```

**Group Formation in MockNcclGroup**

Sources: [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc:26-160]()

For details on specific strategy logic, see [Parallelism Policies](#6.1).

---

## Collective Communication Operations

SimAI implements the standard collective communication operations used in distributed deep learning. Each operation is defined by the `ComType` enumeration and can be implemented using different algorithms.

### Communication Type Enumeration

The `ComType` enum defines the supported collective operations within the MockNccl namespace:

```cpp
enum class ComType {
  None,
  Reduce_Scatter,    // Reduce and distribute chunks
  All_Gather,        // Gather data from all ranks
  All_Reduce,        // Reduce and broadcast result
  All_to_All,        // Personalized all-to-all exchange
  All_Reduce_All_to_All  // Compound operation
};
```

Sources: [astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h:70-77]()

### Collective Operation Characteristics

```mermaid
graph LR
    subgraph Operations["Collective Operations"]
        AR["AllReduce<br/>ComType::All_Reduce"]
        AG["AllGather<br/>ComType::All_Gather"]
        RS["ReduceScatter<br/>ComType::Reduce_Scatter"]
        A2A["AlltoAll<br/>ComType::All_to_All"]
    end
    
    subgraph Patterns["Communication Patterns"]
        AR --> ARPat["All ranks send/recv<br/>Result: reduced data on all"]
        AG --> AGPat["All ranks send chunks<br/>Result: full data on all"]
        RS --> RSPat["All ranks send/recv<br/>Result: reduced chunks distributed"]
        A2A --> A2APat["Personalized exchange<br/>Each rank sends unique data"]
    end
    
    subgraph Algorithms["Implementation Algorithms"]
        ARPat --> RingAlgo["Ring<br/>Tree<br/>NVLS"]
        AGPat --> RingAlgo
        RSPat --> RingAlgo
        A2APat --> DirectAlgo["Direct P2P"]
    end
```

**Collective Operations and Implementation Algorithms**

Sources: [astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h:70-77](), [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc:138-158]()

For details on the mathematical models of these operations, see [Collective Communication Models](#6.2).

---

## Communication Implementation Architecture

SimAI's communication system is built on a flow model abstraction that decomposes high-level collective operations into sequences of point-to-point message flows. This approach mirrors how real NCCL implementations work, allowing accurate simulation of communication patterns and network contention.

### Core Components

```mermaid
graph TB
    subgraph Application["Application Layer"]
        Workload["Workload/Layer<br/>Requests collective operation"]
    end
    
    subgraph MockNccl["Mock NCCL Layer"]
        Group["MockNcclGroup<br/>Group management<br/>genFlowModels()"]
        Channels["Channel Structures<br/>RingChannels<br/>TreeChannels<br/>NVLStreechannels"]
        FlowGen["Flow Generators<br/>genAllReduceFlowModels()<br/>genAllGatherFlowModels()<br/>genReduceScatterFlowModels()<br/>genAlltoAllFlowModels()"]
    end
    
    subgraph FlowModel["Flow Model Layer"]
        FlowModels["FlowModels<br/>Map of SingleFlow objects"]
        SingleFlow["SingleFlow<br/>src, dest, size<br/>prev_ranks, parent_flows<br/>child_flows"]
    end
    
    subgraph Network["Network Backend"]
        NetAPI["AstraNetworkAPI<br/>sim_send()<br/>sim_recv()"]
        NS3["NS-3 Backend<br/>Packet-level simulation"]
        Analytical["Analytical Backend<br/>Bus bandwidth model"]
    end
    
    Workload --> Group
    Group --> Channels
    Group --> FlowGen
    FlowGen --> FlowModels
    FlowModels --> SingleFlow
    SingleFlow --> NetAPI
    NetAPI --> NS3
    NetAPI --> Analytical
```

**Communication Implementation Architecture**

Sources: [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h:113-138](), [astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h:25-62](), [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:63-71]()

### CollectiveImplementationType

The system supports multiple implementation algorithms for each collective operation, selected during topology construction:

| Implementation Type | Description | Use Case |
|---------------------|-------------|----------|
| `Ring` | Ring-based algorithm with N-1 steps | Default for most collectives |
| `NcclFlowModel` | NCCL-style flow model simulation | Accurate NCCL behavior |
| `NcclTreeFlowModel` | NCCL tree implementation | NCCL tree collectives |
| `DoubleBinaryTree` | Dual tree structure | High bandwidth utilization |

Sources: [astra-sim-alibabacloud/astra-sim/system/topology/GeneralComplexTopology.cc:40-90]()

---

## Flow Model Generation

The flow model system allows SimAI to accurately simulate collective communication by decomposing operations into a directed acyclic graph (DAG) of point-to-point flows.

### SingleFlow Structure

A `SingleFlow` represents one point-to-point message transfer with dependency information:

```cpp
struct SingleFlow {
  int flow_id;              // Unique identifier
  int src;                  // Source rank
  int dest;                 // Destination rank
  uint64_t flow_size;       // Message size in bytes
  vector<int> prev;         // Ranks this flow depends on
  vector<int> parent_flow_id; // Parent flow IDs (dependencies)
  vector<int> child_flow_id;  // Child flow IDs (dependents)
  int channel_id;           // Channel identifier
  int chunk_id;             // Chunk index
  int chunk_count;          // Total chunks
  string conn_type;         // Connection type (RING/TREE/NVLS)
};
```

Sources: [astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h:25-62]()

### Flow Generation Process

```mermaid
graph TB
    Request["Collective Request<br/>ComType, data_size, rank, GroupType"]
    
    Lookup["getFlowModels()<br/>Check cache by flow_model_name"]
    
    Cache{{"Flow Model<br/>Cached?"}}
    
    Generate["genFlowModels()<br/>Route to specific generator"]
    
    subgraph Generators["Operation-Specific Generators"]
        GenAR["genAllReduceFlowModels()"]
        GenAG["genAllGatherFlowModels()"]
        GenRS["genReduceScatterFlowModels()"]
        GenA2A["genAlltoAllFlowModels()"]
    end
    
    FlowMap["FlowModels map<br/>channel_id, flow_id → SingleFlow"]
    
    Return["Return shared_ptr to<br/>FlowModels"]
    
    Request --> Lookup
    Lookup --> Cache
    Cache -->|"Yes"| Return
    Cache -->|"No"| Generate
    
    Generate --> GenAR
    Generate --> GenAG
    Generate --> GenRS
    Generate --> GenA2A
    
    GenAR --> FlowMap
    GenAG --> FlowMap
    GenRS --> FlowMap
    GenA2A --> FlowMap
    
    FlowMap --> Return
```

**Flow Model Generation Pipeline**

Sources: [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc:138-158](), [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h:138-158]()

For a deep dive into the Mock NCCL implementation and its algorithms, see [Mock NCCL Implementation](#6.3).

---

## Network Integration and Flow Execution

Once flow models are generated, they are executed through the `AstraNetworkAPI`. The NS-3 backend provides packet-level simulation of these flows.

### Network API Methods

The `ASTRASimNetwork` class implements the communication interface:

| Method | Purpose | Implementation Detail |
|--------|---------|----------------------|
| `sim_send()` | Initiate send operation | Calls `SendFlow()` to create NS-3 RdmaClient |
| `sim_recv()` | Register receive operation | Manages `recvHash` and `expeRecvHash` for matching |
| `sim_get_time()` | Get simulation time | Returns `Simulator::Now()` in nanoseconds |

Sources: [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:92-153]()

### NS-3 Integration Flow

The NS-3 backend provides packet-level network simulation by mapping flows to RDMA applications:

```mermaid
graph TB
    subgraph SimAISys["SimAI System Layer"]
        SendReq["Send Request<br/>with FlowModels"]
        RecvReg["Receive Registration<br/>with FlowModels"]
    end
    
    subgraph NS3Frontend["NS-3 Frontend (ASTRASimNetwork)"]
        SimSend["sim_send()<br/>Create task1 struct<br/>sentHash[tag, src, dst]"]
        SimRecv["sim_recv()<br/>Create task1 struct<br/>expeRecvHash[tag, src, dst]"]
        SendFlow["SendFlow()<br/>Create RdmaClientHelper"]
    end
    
    subgraph NS3Core["NS-3 Core"]
        RdmaClient["RdmaClient Application"]
        Network["Network Topology<br/>Switches, Links"]
    end
    
    SendReq --> SimSend
    RecvReg --> SimRecv
    
    SimSend --> SendFlow
    SendFlow --> RdmaClient
    RdmaClient --> Network
```

**NS-3 Integration Flow**

Sources: [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:107-133](), [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:107-164]()

### Flow Tag System

Communication flows carry metadata through the `ncclFlowTag` structure, which is essential for matching sends and receives in the simulator:

```cpp
struct ncclFlowTag {
  int sender_node;           
  int receiver_node;         
  int tag_id;                
  int channel_id;            
  int current_flow_id;       
  int child_flow_id;         
  bool nvls_on;              
};
```

Sources: [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:54-74](), [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:141-153]()

---

## Summary

SimAI's communication and parallelism system provides:

1. **Flexible Parallelism**: Support for TP, DP, PP, EP, and hybrid strategies with automatic group formation in `MockNcclGroup`.
2. **Standard Collectives**: Implementation of AllReduce, AllGather, ReduceScatter, and AlltoAll via flow models.
3. **Accurate Modeling**: Flow-based decomposition captures dependencies and network contention accurately.
4. **Network Integration**: Seamless mapping of communication flows to NS-3 RDMA simulations via `AstraNetworkAPI`.

For implementation details of specific parallelism policies, see [Parallelism Policies](#6.1). For details on collective communication algorithms, see [Collective Communication Models](#6.2). For the MockNccl implementation architecture, see [Mock NCCL Implementation](#6.3).

---

