<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/slime · page 9 Advanced SGLang Features · fetched 2026-11-26 -->

# Advanced SGLang Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile](docker/Dockerfile)
- [docker/patch/latest/megatron.patch](docker/patch/latest/megatron.patch)
- [docker/patch/latest/sglang.patch](docker/patch/latest/sglang.patch)
- [docker/version.txt](docker/version.txt)

</details>



This page provides a high-level overview of advanced SGLang capabilities enabled by slime's extensive patches to the SGLang inference engine (`docker/patch/latest/sglang.patch`). These enhancements are critical for efficient distributed RL training, supporting prefill-decode disaggregation, non-sequential attention (NSA) with context parallelism, multi-model deployments, fault tolerance, and speculative decoding.

As this is a parent page, it introduces these topics at a high level. For detailed implementation and technical deep dives, refer to the respective child pages linked below.

For related SGLang configuration details, see [Rollout and SGLang Configuration](#4.4). For the overall rollout system architecture, see [Rollout System](#6).

Sources: [docker/patch/latest/sglang.patch:1-141](), [docker/Dockerfile:1-125]()

## SGLang Integration Architecture

Slime applies targeted patches to SGLang via `docker/patch/latest/sglang.patch` and integrates specialized runtimes like `sgl-router` [docker/Dockerfile:96-97]() and `MooncakeKVManager` [docker/patch/latest/sglang.patch:1-141]() to coordinate training actors with rollout engine groups.

Title: "SGLang Integration and Actor Hierarchy"
```mermaid
graph TB
    subgraph SlimeTrainingLayer["SlimeTrainingLayer"]
        TRAIN["MegatronTrainRayActor"]
    end
    
    subgraph RolloutManagement["RolloutManagement"]
        RM["RolloutManager"]
    end

    subgraph SGLangServingInfrastructure["SGLangServingInfrastructure"]
        ROUTER["sglang_router"]
        
        subgraph ServerGroup["ServerGroup"]
            ENGINE_R0["SGLangEngineRank0"]
            ENGINE_R1["SGLangEngineRank1"]
        end
        
        subgraph PatchedSGLangProcess["PatchedSGLangProcess"]
            SRV["HttpServer"]
            KVMGR["MooncakeKVManager"]
            SCHED["SchedulerDisaggregationDecodeMixin"]
            DPQ["DecodePreallocQueue"]
            DTQ["DecodeTransferQueue"]
        end
    end

    TRAIN -->|"WeightUpdates"| ENGINE_R0
    RM --> ROUTER
    ROUTER -->|"HTTPRequest"| SRV
    SRV --> SCHED
    SCHED --> KVMGR
    KVMGR --> DPQ
    DPQ --> DTQ
    ENGINE_R0 -->|"Spawn"| SRV
```

Sources: [docker/patch/latest/sglang.patch:1-141](), [docker/Dockerfile:96-97]()

| Component | Code Entity | Purpose |
| :--- | :--- | :--- |
| **SGLangEngine** | `SGLangEngine` | Ray actor wrapping SGLang server instances and managing lifecycle. |
| **DecodePreallocQueue** | `DecodePreallocQueue` [docker/patch/latest/sglang.patch:110-141]() | Handles metadata reception, memory management hooks, and pre-allocation for decode ranks. |
| **MooncakeKVManager** | `MooncakeKVManager` [docker/patch/latest/sglang.patch:1-141]() | Manages KV cache transfer and buffer registration/deregistration for disaggregated setups. |
| **SGLang Router** | `sglang_router` [docker/Dockerfile:96-97]() | Load balancer used to route requests to appropriate engine groups. |

Sources: [docker/patch/latest/sglang.patch:1-141](), [docker/Dockerfile:96-97]()

---

## Overview of Advanced Capabilities

### 9.1. Prefill-Decode Disaggregation
Prefill-Decode (PD) disaggregation separates the prefill and decode execution phases across distinct GPU pools. Slime patches SGLang's `DecodePreallocQueue`, `DecodeTransferQueue`, and `MooncakeKVManager` to streamline KV cache transfers and manage bootstrap/transfer timeouts via environment variables like `SGLANG_DISAGGREGATION_TRANSFER_TIMEOUT` [docker/patch/latest/sglang.patch:114-141](). For details, see [Prefill-Decode Disaggregation](#9.1).

Sources: [docker/patch/latest/sglang.patch:114-141]()

### 9.2. NSA and Context Parallelism
Non-Sequential Attention (NSA) and context parallelism integrations allow SGLang to handle long-context workloads efficiently during RL rollouts, utilizing dynamic sparse attention mechanisms (`--nsa-prefill-backend` and `--nsa-decode-backend`) [docker/patch/latest/sglang.patch:21-37](). For details, see [NSA and Context Parallelism](#9.2).

Sources: [docker/patch/latest/sglang.patch:21-37]()

### 9.3. Multi-Model Deployment
Slime supports complex deployments running multiple model variants or server roles configured via YAML files and SGLang multi-model server group specifications [docker/patch/latest/sglang.patch:1-141](). For details, see [Multi-Model Deployment](#9.3).

Sources: [docker/patch/latest/sglang.patch:1-141]()

### 9.4. Fault Tolerance and Health Monitoring
To ensure stability during prolonged training runs, SGLang patches introduce robust timeout detection, engine recovery routines, and memory occupation release/resume hooks in queues to prevent dead worker hangs [docker/patch/latest/sglang.patch:114-141](). For details, see [Fault Tolerance and Health Monitoring](#9.4).

Sources: [docker/patch/latest/sglang.patch:114-141]()

### 9.5. Speculative Decoding
Advanced speculative decoding pipelines leverage draft models and multi-token prediction (MTP) architectures within SGLang to accelerate rollout generation throughput during on-policy data collection [docker/patch/latest/sglang.patch:1-44](). For details, see [Speculative Decoding](#9.5).

Sources: [docker/patch/latest/sglang.patch:1-44]()

---

## Configuration and Request Flow Mapping

To bridge natural language descriptions of SGLang advanced features to concrete code entities, the following diagram maps argument parsers, server argument structures, and router routing paths during initialization and execution.

Title: "Advanced Feature Request and Argument Flow"
```mermaid
graph LR
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        CLI["CLIArguments"]
        CONFIG["YAMLConfig"]
        ROUTING["LoadBalancing"]
    end

    subgraph CodeEntitySpace["CodeEntitySpace"]
        PARSER["ExecKernel"]
        SERVERARGS["ServerArgs"]
        ROUTERARGS["RouterArgs"]
        LAUNCH["sglang_router"]
    end

    CLI -->|"ParsedBy"| PARSER
    PARSER --> SERVERARGS
    PARSER --> ROUTERARGS
    CONFIG -->|"DefinesServerGroups"| SERVERARGS
    ROUTING -->|"DispatchedVia"| LAUNCH
```

Sources: [docker/patch/latest/sglang.patch:1-44](), [docker/Dockerfile:96-97]()

---

