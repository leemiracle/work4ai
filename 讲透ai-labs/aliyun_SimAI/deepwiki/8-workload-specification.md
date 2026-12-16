<!-- source: DeepWiki mcp.deepwiki.com · repo aliyun/SimAI · page 8 Workload Specification · fetched 2026-11-19 -->

# Workload Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim-alibabacloud/astra-sim/workload/Workload.hh](astra-sim-alibabacloud/astra-sim/workload/Workload.hh)
- [docs/images/SimAI_Arc.png](docs/images/SimAI_Arc.png)
- [example/busbw.yaml](example/busbw.yaml)
- [example/microAllReduce.txt](example/microAllReduce.txt)
- [example/workload_analytical.txt](example/workload_analytical.txt)

</details>



This document describes the workload file format used to configure training and inference simulations in SimAI. Workload files define the sequence of computational layers, their compute times, and communication operations that the simulator executes.

For information about running simulations with workloads, see [Quick Start Guide](#2.2). For details on generating workloads using AICB, see [AICB Integration](#10.1). For layer execution internals, see [Workload and Layer Management](#5.2).

## Overview

Workload files are text-based configuration files that specify:
- **Parallelism strategy**: The distributed training approach (data parallel, model parallel, hybrid, etc.)
- **System topology parameters**: GPU counts, parallelism degrees (TP, DP, EP, PP)
- **Layer definitions**: Compute times and communication operations for each layer
- **Training loop structure**: Forward pass, weight gradient, and input gradient phases

The workload is parsed by the `Workload::initialize_workload()` function in [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1134-1497]() and executed according to the specified `ParallelismPolicy` enumeration in [astra-sim-alibabacloud/astra-sim/workload/Workload.hh:34-48]().

Sources: [astra-sim-alibabacloud/astra-sim/workload/Workload.cc](), [astra-sim-alibabacloud/astra-sim/workload/Workload.hh]()

## File Format Structure

A workload file consists of three main sections:

```mermaid
graph TB
    WorkloadFile["Workload File"]
    Header["Header Line<br/>Parallelism + Parameters"]
    LayerCount["Layer Count Line<br/>Number of Layers"]
    LayerDefs["Layer Definitions<br/>One Line Per Layer"]
    
    WorkloadFile --> Header
    WorkloadFile --> LayerCount
    WorkloadFile --> LayerDefs
    
    Header --> Policy["ParallelismPolicy"]
    Header --> Params["model_parallel_NPU_group<br/>ep, pp, vpp, ga, all_gpus"]
    Header --> Optional["Optional: checkpoints,<br/>pp_comm size"]
    
    LayerDefs --> LayerLine["layer_id dependency<br/>fwd_compute fwd_comm_type fwd_comm_size<br/>ig_compute ig_comm_type ig_comm_size<br/>wg_compute wg_comm_type wg_comm_size<br/>wg_update_time"]
```

**Sources:** [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1152-1277](), [example/workload_analytical.txt:1-2]()

## Header Line Specification

The header line defines the parallelism strategy and system configuration. It is parsed in [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1152-1269]().

### Basic Format

```
<PARALLELISM_POLICY> model_parallel_NPU_group: <TP> ep: <EP> pp: <PP> vpp: <VPP> ga: <GA> all_gpus: <TOTAL_GPUS>
```

### Header Parameters

| Parameter | Variable Name | Description | Code Reference |
|-----------|--------------|-------------|----------------|
| `PARALLELISM_POLICY` | `parallelismPolicy` | Training/inference execution strategy | [Workload.hh:83]() |
| `model_parallel_NPU_group` | `model_parallel_npu_group` | Tensor parallelism degree | [Workload.hh:76]() |
| `ep` | `expert_parallel_npu_group` | Expert parallelism degree (for MoE) | [Workload.hh:77]() |
| `pp` | `pipeline_model_parallelism` | Pipeline parallelism stages | [Workload.hh:78]() |
| `vpp` | `vpp` | Virtual pipeline parallelism degree | [Workload.hh:81]() |
| `ga` | `GA` | Gradient accumulation steps | [Workload.hh:79]() |
| `all_gpus` | `all_gpus` | Total GPU count in system | [Workload.hh:80]() |

### Optional Parameters

| Parameter | Description | Usage |
|-----------|-------------|-------|
| `checkpoints: <N> <layer_ids...>` | Activation checkpointing layers | For `HYBRID_TRANSFORMER_FWD_IN_BCKWD` |
| `checkpoint_initiates: <N> <layer_ids...>` | Layers initiating recomputation | For `HYBRID_TRANSFORMER_FWD_IN_BCKWD` |
| `pp_comm: <SIZE>` | Pipeline communication size (bytes) | Required when `pp > 1` |
| `DLRM_LAST_BOTTOM_LAYER: <N>` | Last bottom MLP layer index | For `HYBRID_DLRM` |

### Example Header

```
HYBRID_TRANSFORMER_FWD_IN_BCKWD model_parallel_NPU_group: 2 ep: 16 pp: 12 vpp: 8 ga: 24 all_gpus: 9216 checkpoints: 0 checkpoint_initiates: 0 pp_comm 50331648
```

**Sources:** [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1152-1269](), [example/workload_analytical.txt:1](), [astra-sim-alibabacloud/astra-sim/workload/Workload.hh:76-83]()

## Parallelism Policies

The `ParallelismPolicy` enum determines how the workload executes. Each policy corresponds to a specific iteration function.

```mermaid
graph LR
    subgraph "ParallelismPolicy Enum"
        DATA["Data"]
        TRANSFORMER["Transformer"]
        TRANS_FWD["TransformerFwdInBckwd"]
        DLRM["DLRM / DLRMEnhanced"]
        MODEL["Model"]
        HYBRID_DM["HybridDataModel"]
        HYBRID_MD["HybridModelData"]
        CUSTOM["HybridCustomized"]
        DIST_INF["DistributedInference"]
        MICRO["MicroBenchmark"]
    end
    
    subgraph "Iteration Functions"
        IterData["iterate_data_parallel()"]
        IterTrans["iterate_hybrid_parallel_Transformer()"]
        IterTransFwd["iterate_hybrid_parallel_Transformer_fwd_in_bckwd()"]
        IterDLRM["iterate_hybrid_parallel_DLRM()"]
        IterModel["iterate_model_parallel()"]
        IterHybDM["iterate_hybrid_parallel_data_model()"]
        IterHybMD["iterate_hybrid_parallel_model_data()"]
        IterCustom["iterate_hybrid_parallel_customized()"]
        IterDistInf["iterate_distributed_inference()"]
        IterMicro["iterate_micro_benchmark()"]
    end
    
    DATA --> IterData
    TRANSFORMER --> IterTrans
    TRANS_FWD --> IterTransFwd
    DLRM --> IterDLRM
    MODEL --> IterModel
    HYBRID_DM --> IterHybDM
    HYBRID_MD --> IterHybMD
    CUSTOM --> IterCustom
    DIST_INF --> IterDistInf
    MICRO --> IterMicro
```

### Policy String Mappings

The `decode_parallelsim()` function maps strings to enum values:

| String | ParallelismPolicy | Iteration Function |
|--------|------------------|-------------------|
| `DATA` | `ParallelismPolicy::Data` | [Workload.cc:242-308]() |
| `HYBRID_TRANSFORMER` | `ParallelismPolicy::Transformer` | [Workload.cc:700-790]() |
| `HYBRID_TRANSFORMER_FWD_IN_BCKWD` | `ParallelismPolicy::TransformerFwdInBckwd` | [Workload.cc:791-929]() |
| `HYBRID_DLRM` | `ParallelismPolicy::DLRM` | [Workload.cc:930-1027]() |
| `HYBRID_DLRM_ENHANCED` | `ParallelismPolicy::DLRMEnhanced` | [Workload.cc:930-1027]() |
| `MODEL` | `ParallelismPolicy::Model` | [Workload.cc:613-699]() |
| `HYBRID_DATA_MODEL` | `ParallelismPolicy::HybridDataModel` | [Workload.cc:399-488]() |
| `HYBRID_MODEL_DATA` | `ParallelismPolicy::HybridModelData` | [Workload.cc:489-578]() |
| `HYBRID_CUSTOMIZED` | `ParallelismPolicy::HybridCustomized` | [Workload.cc:309-398]() |
| `DISTRIBUTED_INFERENCE` | `ParallelismPolicy::DistributedInference` | [Workload.cc:579-612]() |
| `MICRO` | `ParallelismPolicy::MicroBenchmark` | [Workload.cc:231-241]() |

**Sources:** [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1046-1071](), [astra-sim-alibabacloud/astra-sim/workload/Workload.hh:34-48]()

## Layer Count Line

The second line specifies the total number of layers. This value is read into `Workload::SIZE` and used to allocate the `layers` array:

```cpp
// Example from Workload.cc:1274-1280
lines = std::stoi(secondline);
SIZE = lines;
layers = new Layer*[SIZE];
```

**Example:**
```
1789
```

This indicates 1789 layers will follow in the workload file.

**Sources:** [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1274-1280](), [example/workload_analytical.txt:2]()

## Layer Specification Format

Each subsequent line defines a single layer with compute times and communication operations. The format has 12 fields:

### Field Structure

```
<layer_id> <dependency> <fwd_compute> <fwd_comm_type> <fwd_comm_size> <ig_compute> <ig_comm_type> <ig_comm_size> <wg_compute> <wg_comm_type> <wg_comm_size> <wg_update_time>
```

### Field Definitions

| Field Position | Variable | Type | Description |
|----------------|----------|------|-------------|
| 1 | `id` | string | Layer identifier (descriptive name) |
| 2 | `depen` | int | Dependency count (unused, typically -1) |
| 3 | `fp_compute_time` | Tick | Forward pass compute time in ticks |
| 4 | `fp_comm_type_s` | string | Forward pass collective type |
| 5 | `fp_comm_size` | uint64_t | Forward pass communication size (bytes) |
| 6 | `ig_compute_time` | Tick | Input gradient compute time in ticks |
| 7 | `ig_comm_type_s` | string | Input gradient collective type |
| 8 | `ig_comm_size` | uint64_t | Input gradient communication size (bytes) |
| 9 | `wg_compute_time` | Tick | Weight gradient compute time in ticks |
| 10 | `wg_comm_type_s` | string | Weight gradient collective type |
| 11 | `wg_comm_size` | uint64_t | Weight gradient communication size (bytes) |
| 12 | `wg_update_time` | Tick | Weight update time in ticks |

### Parsing Implementation

The fields are parsed in [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1281-1308]():

```cpp
std::string id;
inFile >> id;
int depen;
inFile >> depen;

Tick fp_compute_time;
inFile >> fp_compute_time;
std::string fp_comm_type_s;
inFile >> fp_comm_type_s;
uint64_t fp_comm_size;
inFile >> fp_comm_size;
// ... similar for ig and wg
```

**Sources:** [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1281-1308](), [example/workload_analytical.txt:3-1789]()

## Communication Types

Communication types specify collective operations. The string format and optional group suffixes determine the `ComType` and `MockNccl::GroupType`.

```mermaid
graph TB
    subgraph "Communication Type Parsing"
        CommStr["Communication String"]
        BaseType["Base Collective Type"]
        Suffix["Optional Group Suffix"]
        
        CommStr --> BaseType
        CommStr --> Suffix
        
        BaseType --> ComType["ComType enum"]
        Suffix --> GroupType["MockNccl::GroupType"]
    end
    
    subgraph "Base Types"
        ALLREDUCE["ALLREDUCE"]
        ALLGATHER["ALLGATHER"]
        REDUCESCATTER["REDUCESCATTER"]
        ALLTOALL["ALLTOALL"]
        ALLREDUCEALLTOALL["ALLREDUCEALLTOALL"]
        NONE["NONE"]
    end
    
    subgraph "Group Suffixes"
        NoSuffix["(no suffix) → DP"]
        EP_Suffix["_EP → EP"]
        DP_EP_Suffix["_DP_EP → DP_EP"]
    end
    
    ComType --> ALLREDUCE
    ComType --> ALLGATHER
    ComType --> REDUCESCATTER
    ComType --> ALLTOALL
    ComType --> ALLREDUCEALLTOALL
    ComType --> NONE
    
    GroupType --> NoSuffix
    GroupType --> EP_Suffix
    GroupType --> DP_EP_Suffix
```

### Communication Type Mappings

| String Format | ComType | GroupType | Example |
|---------------|---------|-----------|---------|
| `ALLREDUCE` | `All_Reduce` | `DP` | Standard data parallel all-reduce |
| `ALLREDUCE_EP` | `All_Reduce` | `EP` | Expert parallel all-reduce |
| `ALLREDUCE_DP_EP` | `All_Reduce` | `DP_EP` | Combined DP+EP all-reduce |
| `ALLGATHER` | `All_Gather` | `DP` | Data parallel all-gather |
| `ALLGATHER_EP` | `All_Gather` | `EP` | Expert parallel all-gather |
| `REDUCESCATTER` | `Reduce_Scatter` | `DP` | Data parallel reduce-scatter |
| `REDUCESCATTER_EP` | `Reduce_Scatter` | `EP` | Expert parallel reduce-scatter |
| `ALLTOALL` | `All_to_All` | `DP` | All-to-all communication |
| `ALLTOALL_EP` | `All_to_All` | `EP` | Expert parallel all-to-all |
| `ALLREDUCEALLTOALL` | `All_Reduce_All_to_All` | `DP` | Fused all-reduce + all-to-all |
| `NONE` | `None` | `NONE` | No communication |

### Parsing Logic

The communication type parsing is implemented in [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1318-1434]() using substring matching:

```cpp
if (wg_comm_type_s.substr(0,9) == "ALLREDUCE") {
  wg_type = ComType::All_Reduce;
  if(wg_comm_type_s == "ALLREDUCE"){
    wg_group_type = MockNccl::GroupType::DP;
  } else if(wg_comm_type_s == "ALLREDUCE_EP"){
    wg_group_type = MockNccl::GroupType::EP;
  } // ... etc
}
```

**Sources:** [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1318-1434](), [example/workload_analytical.txt:3-20]()

## Example Workload Layers

### Embedding Layer Example

```
embedding_layer	-1	622731	ALLREDUCE	50331648	1	NONE	0	15091072	NONE	0	100
```

| Field | Value | Meaning |
|-------|-------|---------|
| `layer_id` | `embedding_layer` | Embedding layer |
| `dependency` | `-1` | No dependency |
| `fwd_compute` | `622731` | Forward compute: 622,731 ticks |
| `fwd_comm_type` | `ALLREDUCE` | DP all-reduce for forward |
| `fwd_comm_size` | `50331648` | 48 MB communication |
| `ig_compute` | `1` | Minimal input gradient compute |
| `ig_comm_type` | `NONE` | No input gradient communication |
| `ig_comm_size` | `0` | 0 bytes |
| `wg_compute` | `15091072` | Weight gradient: 15M ticks |
| `wg_comm_type` | `NONE` | No weight gradient comm |
| `wg_comm_size` | `0` | 0 bytes |
| `wg_update_time` | `100` | Weight update: 100 ticks |

### MoE Layer Examples

```
mlp_moelayer	-1	7956367	ALLGATHER	1572864	7956367	ALLGATHER	1572864	1	NONE	0	100
mlp_moelayer	-1	1	ALLTOALL_EP	100663296	1	ALLTOALL_EP	100663296	1	NONE	0	100
```

MoE layers demonstrate:
- Regular tensor parallel all-gather operations.
- Expert routing with `ALLTOALL_EP` (EP group).

**Sources:** [example/workload_analytical.txt:9-14]()

## Integration with Simulation

The workload specification integrates with the simulation engine through several key components:

```mermaid
graph TB
    subgraph "Workload File Processing"
        WF["Workload File<br/>(text format)"]
        InitWL["Workload::initialize_workload()"]
        LayerArray["Layer** layers<br/>Array of Layer objects"]
    end
    
    subgraph "Execution Flow"
        Call["Workload::call()"]
        Policy["ParallelismPolicy<br/>determines iteration"]
        IterFunc["iterate_*_parallel()"]
        LayerExec["Layer execution<br/>compute + comm"]
    end
    
    subgraph "System Integration"
        Sys["Sys (system coordinator)"]
        EventQueue["Event scheduling"]
        Network["Network backend<br/>(Analytical/NS3/Physical)"]
    end
    
    WF --> InitWL
    InitWL --> LayerArray
    
    LayerArray --> Call
    Call --> Policy
    Policy --> IterFunc
    IterFunc --> LayerExec
    
    LayerExec --> Sys
    Sys --> EventQueue
    EventQueue --> Network
```

### Key Integration Points

| Component | Function | File Reference |
|-----------|----------|----------------|
| Workload initialization | `Workload::initialize_workload()` | [Workload.cc:1134-1497]() |
| Execution dispatch | `Workload::call()` | [Workload.cc:87-119]() |
| Policy decoding | `Workload::decode_parallelsim()` | [Workload.cc:1046-1071]() |
| Layer creation | `Layer` constructor | Called from [Workload.cc:1435-1497]() |

**Sources:** [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:87-119, 1134-1497](), [astra-sim-alibabacloud/astra-sim/workload/Workload.hh:50-123]()

## Bus Bandwidth Configuration

When running in analytical mode, workload files are paired with a bus bandwidth configuration file (`busbw.yaml`) that specifies communication bandwidths for different parallelism types.

**Example busbw.yaml:**
```yaml
TP:
  allreduce,: 300
  allgather,: 280
DP:
  allgather,: 380
EP:
  alltoall,: 80
```

For more details, see [Bus Bandwidth Configuration](#9.2).

**Sources:** [example/busbw.yaml]()

## Child Pages
- [Workload File Format](#8.1) — Explain the workload file syntax, parallelism parameters, and layer specifications
- [Layer Configuration](#8.2) — Detail how to specify individual layers with compute times and communication operations
- [Example Workloads](#8.3) — Provide annotated examples of workload files for common models like Transformers and MoE

---

