<!-- source: DeepWiki mcp.deepwiki.com · repo aliyun/SimAI · page 11 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc](astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc)
- [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/common.h](astra-sim-alibabacloud/astra-sim/network_frontend/ns3/common.h)
- [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h](astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h)
- [astra-sim-alibabacloud/astra-sim/system/Common.hh](astra-sim-alibabacloud/astra-sim/system/Common.hh)
- [astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h](astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h)
- [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc](astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc)
- [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h](astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h)
- [astra-sim-alibabacloud/astra-sim/system/topology/GeneralComplexTopology.cc](astra-sim-alibabacloud/astra-sim/system/topology/GeneralComplexTopology.cc)
- [astra-sim-alibabacloud/astra-sim/workload/Workload.cc](astra-sim-alibabacloud/astra-sim/workload/Workload.cc)
- [docs/Tutorial.md](docs/Tutorial.md)
- [docs/images/Sim-phynet_finished.png](docs/images/Sim-phynet_finished.png)
- [vidur-alibabacloud/README.md](vidur-alibabacloud/README.md)

</details>



This page defines the core types, enumerations, and constants used throughout SimAI. These definitions are primarily located in [astra-sim-alibabacloud/astra-sim/system/Common.hh:1-148]() and form the foundation for workload specification, event simulation, and performance modeling.

## Core Type Definitions

### Tick - Simulation Time Unit

```cpp
typedef unsigned long long Tick;
```

The `Tick` type represents discrete simulation time in nanoseconds. All timing calculations and event scheduling use this 64-bit unsigned integer type.

**Key Constants:**

| Constant | Value | Purpose |
|----------|-------|---------|
| `CLOCK_PERIOD` | 1 | Base clock period in nanoseconds |
| `FREQ` | 1000.0 / CLOCK_PERIOD | Frequency calculation for time conversions |
| `GBps` | 1.0 / (1024³) | Gigabytes per second conversion factor |

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Common.hh:17-20]()

### Simulation Modes

SimAI operates in three modes with different backend implementations:

| Mode | Backend Class | Speed | Fidelity |
|------|---------------|-------|----------|
| **SimAI-Analytical** | `AnalyticalNetwork` | Minutes | Bus bandwidth abstraction |
| **SimAI-Simulation** | `ASTRASimNetwork` | Hours | Packet-level with NS-3 |
| **SimAI-Physical** | `PhysicalNetwork` | Real-time | Actual RDMA hardware |

**Sources:** [README.md:84-98](), [docs/Tutorial.md:3-29]()

### GPUType Enumeration

```cpp
enum class GPUType { A100, A800, H100, H800, NONE, H20 };
```

The `GPUType` enumeration specifies GPU architectures for hardware-specific modeling. This affects NVLink bandwidth, memory characteristics, and compute capabilities.

| GPUType Value | Architecture | Use Case |
|---------------|--------------|----------|
| `GPUType::A100` | NVIDIA Ampere | Production clusters |
| `GPUType::A800` | NVIDIA Ampere (China) | Restricted export variant |
| `GPUType::H100` | NVIDIA Hopper | Latest generation |
| `GPUType::H800` | NVIDIA Hopper (China) | Restricted export variant |
| `GPUType::H20` | NVIDIA Hopper (China) | Specialized variant |
| `GPUType::NONE` | Generic | Custom or unspecified hardware |

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Common.hh:14]()

## ComType - Collective Communication Operations

The `ComType` enumeration defines collective communication patterns used in distributed training and inference:

```cpp
enum class ComType {
  None,
  Reduce_Scatter,
  All_Gather,
  All_Reduce,
  All_to_All,
  All_Reduce_All_to_All,
  All_Reduce_NVLS
};
```

### ComType to Parallelism Mapping

The following diagram bridges the natural language concepts of parallelism to the code entities in `ComType` and `ParallelismPolicy`.

**Natural Language to Code Entity: Parallelism Mapping**

```mermaid
graph TD
    subgraph "Parallelism Space (ParallelismPolicy)"
        TP["ParallelismPolicy::Model (TP)"]
        DP["ParallelismPolicy::Data (DP)"]
        EP["ParallelismPolicy::Transformer (EP)"]
        PP["ParallelismPolicy::Transformer (PP)"]
    end
    
    subgraph "Communication Space (ComType)"
        AllReduce["ComType::All_Reduce"]
        ReduceScatter["ComType::Reduce_Scatter"]
        AllGather["ComType::All_Gather"]
        AllToAll["ComType::All_to_All"]
        NVLS["ComType::All_Reduce_NVLS"]
    end
    
    TP --> AllReduce
    TP --> AllGather
    DP --> AllReduce
    DP --> ReduceScatter
    DP --> AllGather
    EP --> AllToAll
    EP --> ReduceScatter
    EP --> AllGather
    NVLS -.->|"NVSwitch optimization"| TP
```

| ComType Value | Operation | Use Case |
|---------------|-----------|----------|
| `ComType::None` | No communication | Computation-only operations |
| `ComType::All_Reduce` | Sum across ranks, broadcast result | DP weight gradients, TP activations |
| `ComType::Reduce_Scatter` | Sum across ranks, distribute chunks | DP gradient aggregation |
| `ComType::All_Gather` | Gather distributed data, broadcast | DP parameter gathering, EP expert outputs |
| `ComType::All_to_All` | Personalized all-to-all exchange | EP expert routing, sequence parallelism |
| `ComType::All_Reduce_NVLS` | AllReduce via NVLink Switch | Single-node TP with NVSwitch |

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Common.hh:21-29](), [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:94-118]()

## CollectiveImplementationType - Communication Algorithms

The `CollectiveImplementationType` enumeration specifies the algorithm used to execute collective operations:

```cpp
enum class CollectiveImplementationType {
  Ring, 
  OneRing,
  Direct, 
  OneDirect,
  AllToAll,
  DoubleBinaryTreeLocalAllToAll,
  LocalRingNodeA2AGlobalDBT,
  HierarchicalRing,
  DoubleBinaryTree,
  HalvingDoubling,  
  OneHalvingDoubling,
  NcclFlowModel,
  NcclTreeFlowModel,
};
```

### Algorithm Characteristics

| Implementation Type | Strategy | Efficiency |
|---------------------|----------|------------|
| `Ring` | N-1 steps | Optimal bandwidth, poor latency |
| `DoubleBinaryTree` | 2·log₂(N) steps | Sub-optimal bandwidth, good latency |
| `HalvingDoubling` | log₂(N) steps | Good bandwidth, optimal latency |
| `NcclFlowModel` | NCCL Ring model | Matches production NCCL behavior |
| `NcclTreeFlowModel` | NCCL Tree model | Matches production NCCL behavior |

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Common.hh:31-45](), [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc:26-160]()

## EventType - Discrete Event Simulation

SimAI uses discrete event simulation managed through the `EventType` enumeration. Events are scheduled at specific `Tick` values and processed by the `Sys` class event loop.

```cpp
enum class EventType {
  NONE, RendezvousSend, RendezvousRecv, CallEvents,
  PacketReceived, PacketSent, PacketSentFinshed,
  TX_DMA, RX_DMA,
  Wight_Grad_Comm_Finished, Input_Grad_Comm_Finished, Fwd_Comm_Finished,
  Workload_Wait, Reduction_Ready, Rec_Finished, Send_Finished,
  Processing_Finished, Delivered,
  Stream_Transfer_Started, Stream_Ready,
  StreamInit, StreamsFinishedIncrease, CommProcessingFinished
  // ... (truncated)
};
```

### Event Categories and Code Usage

The following diagram maps simulation events to the classes and methods that handle or trigger them.

**Code Entity Space: Event Orchestration**

```mermaid
graph TB
    subgraph "System Core (Sys.cc)"
        SysCall["Sys::register_event()"]
        SysProcess["Sys::handle_event()"]
    end
    
    subgraph "Workload Layer (Layer.cc / Workload.cc)"
        WWait["EventType::Workload_Wait"]
        WFinished["EventType::Processing_Finished"]
        CommFwd["EventType::Fwd_Comm_Finished"]
        CommWG["EventType::Wight_Grad_Comm_Finished"]
    end
    
    subgraph "Network Backend (ASTRASimNetwork.cc)"
        PktRecv["EventType::PacketReceived"]
        SendDone["EventType::Send_Finished"]
        RecDone["EventType::Rec_Finished"]
    end
    
    SysCall --> WWait
    SysProcess --> WFinished
    PktRecv --> RecDone
    SendDone --> CommFwd
    SendDone --> CommWG
```

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Common.hh:78-117](), [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:107-193](), [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:87-119]()

## Inference Specific Terminology (Vidur-AlibabaCloud)

With SimAI 1.5+, new terms related to multi-request inference were introduced via the `vidur-alibabacloud` component.

| Term | Definition | Code Pointer |
|------|------------|--------------|
| **PD Disaggregation** | Prefill-Decode Disaggregation; running stages on separate nodes. | [vidur-alibabacloud/README.md:34-35]() |
| **TTFT** | Time to First Token; latency of the prefill stage. | [vidur-alibabacloud/README.md:50]() |
| **TBT / TPOT** | Time Between Tokens / Time Per Output Token; latency of decode steps. | [vidur-alibabacloud/README.md:51]() |
| **MLA** | Multi-head Latent Attention; used in DeepSeek models to reduce KV cache. | [vidur-alibabacloud/README.md:67]() |
| **ParamCounter** | Utility for computing per-layer and per-device parameter counts. | [vidur-alibabacloud/vidur/utils/param_counter.py:1-100]() |
| **MemoryPlanner** | Component that plans GPU memory budget for KV cache and weights. | [vidur-alibabacloud/vidur/scheduler/utils/memory_planner.py:1-100]() |

**Sources:** [vidur-alibabacloud/README.md:10-76]()

## StreamState - Execution Lifecycle

The `StreamState` enumeration tracks the lifecycle of computation and communication streams:

```cpp
enum class StreamState {
  Created,
  Transferring,
  Ready,
  Executing,
  Zombie,
  Dead
};
```

| State | Description |
|-------|-------------|
| `Created` | Instantiated, awaiting dependencies. |
| `Transferring` | Data movement in progress (DMA/RDMA). |
| `Ready` | Dependencies met, awaiting scheduling. |
| `Executing` | Active computation or communication. |
| `Zombie` | Completed, awaiting resource cleanup. |

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Common.hh:70-77]()

## Scheduling Policies

SimAI provides multi-level scheduling control:

### SchedulingPolicy (Basic)
- `FIFO`: First-In-First-Out.
- `LIFO`: Last-In-First-Out.
- `HIGHEST`: Priority-based.

### IntraDimensionScheduling
Controls ordering within a parallelism dimension (e.g., `SmallestFirst` or `LessRemainingPhaseFirst`).

### InterDimensionScheduling
Controls ordering across dimensions (e.g., `RoundRobin` or `OnlineGreedy`).

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Common.hh:47-60]()