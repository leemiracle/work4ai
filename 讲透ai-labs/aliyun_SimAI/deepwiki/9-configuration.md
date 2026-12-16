<!-- source: DeepWiki mcp.deepwiki.com · repo aliyun/SimAI · page 9 Configuration · fetched 2026-11-19 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh](astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh)

</details>



This document covers the configuration system for SimAI, including command-line parameters, workload files, bandwidth configurations, and network topology settings. The configuration system enables users to customize simulation behavior across all operational modes, including training and the recently added multi-request inference mode.

For details on execution parameters, see [Command-Line Parameters](#9.1). For details on bandwidth specification, see [Bus Bandwidth Configuration](#9.2). For details on file-based settings, see [Configuration Files](#9.3).

## Configuration Architecture

The SimAI configuration system consists of multiple interconnected components that handle different aspects of system setup and parameter management. The central hub is the `UserParam` singleton.

### Configuration Data Flow
Title: Configuration System Architecture
```mermaid
graph TB
    subgraph "Configuration Components"
        UserParam["UserParam [AstraParamParse.hh]<br/>Singleton Parameter Store"]
        AstraParamParse["AstraParamParse.hh<br/>Command-line Parser"]
        NetWorkParam["NetWorkParam [AstraParamParse.hh]<br/>Network Configuration"]
        WorkloadFile["workload_analytical.txt<br/>Layer Definitions"]
        BusBWFile["busbw.yaml<br/>Bandwidth Configuration"]
    end
    
    subgraph "Command Line Arguments"
        WorkloadArg["-w/--workload<br/>Workload File Path"]
        GPUArg["-g/--gpus<br/>GPU Count"]
        ResultArg["-r/--result<br/>Output Path"]
        NVLinkArg["-nv/--nvlink<br/>NVLink Bandwidth"]
        NICArg["-nic/--nic_busbw<br/>NIC Bandwidth"]
        OverlapArgs["Overlap Ratios<br/>-dp_o, -tp_o, -ep_o, -pp_o"]
    end
    
    subgraph "Execution Context"
        ParsedParams["Parsed Parameters<br/>Stored in UserParam"]
        SimulationMode["ModeType<br/>ANALYTICAL/MOCKNCCL/ASTRA_SIM"]
        NetworkSetup["Network Setup<br/>Topology Generation"]
    end
    
    WorkloadArg --> AstraParamParse
    GPUArg --> AstraParamParse
    ResultArg --> AstraParamParse
    NVLinkArg --> AstraParamParse
    NICArg --> AstraParamParse
    OverlapArgs --> AstraParamParse
    
    AstraParamParse --> UserParam
    UserParam --> NetWorkParam
    WorkloadFile --> ParsedParams
    BusBWFile --> ParsedParams
    
    ParsedParams --> SimulationMode
    ParsedParams --> NetworkSetup
```
**Sources:** [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:66-98](), [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:45-64]()

## Command-Line Configuration

The `UserParam` class implements a singleton pattern for managing command-line arguments and system-wide configuration parameters [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:66-98]().

### Core Parameters
| Parameter | Short | Description | Default |
|-----------|--------|-------------|---------|
| `--workload` | `-w` | Path to workload configuration file [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:120-121]() | None |
| `--gpus` | `-g` | Number of GPUs for simulation [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:122-123]() | 1 |
| `--result` | `-r` | Output file path for results [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:124-125]() | Auto-generated |
| `--gpus-per-server` | `-g_p_s` | GPUs per server node [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:128-129]() | Required |
| `--nvlink` | `-nv` | NVLink bandwidth (GB/s) [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:130-131]() | -1.0 |
| `--nic_busbw` | `-nic` | NIC bandwidth (GB/s) [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:132-133]() | -1.0 |
| `--gpu_type` | `-g_type` | GPU type (A100, H100, H800, etc.) [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:138-147]() | NONE |

### Overlap Configuration
The system supports configuring overlap ratios for different parallelism dimensions [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:150-157]():
- **Data Parallelism (`-dp_o`)**: Default 0.
- **Tensor Parallelism (`-tp_o`)**: Default 0.
- **Expert Parallelism (`-ep_o`)**: Default 0.
- **Pipeline Parallelism (`-pp_o`)**: Default 1.

**Sources:** [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:100-172](), [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:45-64]()

## Workload and Operational Modes

SimAI supports multiple operational modes defined by the `ModeType` enum [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:36]().

### Operational Modes
- `ANALYTICAL`: Fast simulation using bus bandwidth abstractions.
- `MOCKNCCL`: High-fidelity collective communication modeling (Default) [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:76]().
- `ASTRA_SIM`: Standard Astra-Sim execution.

### Workload Processing
Workload files define the layer-by-layer execution of models. The system uses regex to extract parameters like `tp`, `pp`, and `ep` from workload filenames to automatically configure the simulation environment [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:185-211]().

Title: Parameter Parsing Logic
```mermaid
graph LR
    subgraph "AstraParamParse::parse"
        Input["argc, argv"]
        Loop["Argument Loop"]
        Switch["Parameter Match"]
    end
    
    subgraph "UserParam Singleton"
        W["workload: string"]
        G["gpus: vector<int>"]
        M["mode: ModeType"]
        NW["net_work_param: NetWorkParam"]
    end
    
    subgraph "Network Defaults"
        GP["gpu_type: GPUType"]
        NT["nic_type: char*"]
        OR["Overlap Ratios"]
    end
    
    Input --> Loop
    Loop --> Switch
    Switch --> W
    Switch --> G
    Switch --> M
    Switch --> NW
    NW --> GP
    NW --> NT
    NW --> OR
```
**Sources:** [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:36-172]()

## External Configuration Files

Beyond CLI parameters, SimAI relies on specific file formats for complex configurations.

### Bus Bandwidth Configuration (`busbw.yaml`)
Used primarily in `ANALYTICAL` mode, this file specifies the effective bandwidth for different collective operations (AllReduce, AllGather, etc.) across various parallelism dimensions (TP, DP, EP, PP). For details, see [Bus Bandwidth Configuration](#9.2).

### Multi-Request Inference Configuration
With the release of SimAI 1.5 and 1.6, new configuration mechanisms are introduced for inference:
- **GPU Memory Modeling**: Modeling KV cache and parameter counts [README.md:14-17]().
- **Request Scheduling**: Integration with `vidur-alibabacloud` for complex scheduling scenarios [README.md:23]().
- **Memory Planning**: Independent budgets for Prefill and Decode phases [README.md:17]().

**Sources:** [README.md:14-25](), [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:33]()

---

