<!-- source: DeepWiki mcp.deepwiki.com · repo vllm-project/vllm · page 9 Distributed Execution · fetched 2026-11-19 -->

# Distributed Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/nixl_connector_usage.md](docs/features/nixl_connector_usage.md)
- [tests/distributed/eplb_utils.py](tests/distributed/eplb_utils.py)
- [tests/distributed/test_elastic_ep.py](tests/distributed/test_elastic_ep.py)
- [tests/distributed/test_eplb_algo.py](tests/distributed/test_eplb_algo.py)
- [tests/distributed/test_eplb_events.py](tests/distributed/test_eplb_events.py)
- [tests/distributed/test_eplb_execute.py](tests/distributed/test_eplb_execute.py)
- [tests/distributed/test_eplb_migration_scheduler.py](tests/distributed/test_eplb_migration_scheduler.py)
- [tests/distributed/test_eplb_utils.py](tests/distributed/test_eplb_utils.py)
- [vllm/config/parallel.py](vllm/config/parallel.py)
- [vllm/distributed/elastic_ep/elastic_execute.py](vllm/distributed/elastic_ep/elastic_execute.py)
- [vllm/distributed/elastic_ep/elastic_state.py](vllm/distributed/elastic_ep/elastic_state.py)
- [vllm/distributed/eplb/async_worker.py](vllm/distributed/eplb/async_worker.py)
- [vllm/distributed/eplb/eplb_communicator.py](vllm/distributed/eplb/eplb_communicator.py)
- [vllm/distributed/eplb/eplb_state.py](vllm/distributed/eplb/eplb_state.py)
- [vllm/distributed/eplb/eplb_utils.py](vllm/distributed/eplb/eplb_utils.py)
- [vllm/distributed/eplb/rebalance_execute.py](vllm/distributed/eplb/rebalance_execute.py)
- [vllm/distributed/kv_transfer/kv_connector/v1/nixl/stats.py](vllm/distributed/kv_transfer/kv_connector/v1/nixl/stats.py)
- [vllm/distributed/nixl_utils.py](vllm/distributed/nixl_utils.py)
- [vllm/entrypoints/serve/elastic_ep/api_router.py](vllm/entrypoints/serve/elastic_ep/api_router.py)

</details>



## Purpose and Scope

This page provides an overview of vLLM's distributed execution architecture, covering parallelism strategies, distributed communication infrastructure, multi-process management, KV cache transfer and disaggregated serving, KV offloading, and weight transfer for reinforcement learning integration. As a parent page, it introduces core concepts at a high level and links to dedicated child pages for deep technical details. In the distributed lifecycle, `init_distributed_environment` initializes the global communication backend, while model-parallel groups are established via configuration parameters [vllm/distributed/parallel_state.py:8-23]().

Sources: [vllm/distributed/parallel_state.py:8-23]()

**Diagram: Distributed Execution Subsystems**

```mermaid
flowchart TD
    Dist["DistributedExecution"] --> Strat["ParallelismStrategies"]
    Dist --> Comm["CommunicationInfrastructure"]
    Dist --> Engine["MultiProcessEngineManagement"]
    Dist --> KV["KVCacheTransferAndDisaggregatedServing"]
    Dist --> Offload["KVOffloadingAndTiering"]
    Dist --> Weight["WeightTransferAndRLIntegration"]
```

Sources: [vllm/distributed/parallel_state.py:8-23]()

## Parallelism Strategies

vLLM supports multiple dimensions of parallelism configured via `ParallelConfig` [vllm/config/parallel.py:148-160](). These include Tensor Parallelism (TP) for splitting individual layers across devices, Pipeline Parallelism (PP) for staging layers sequentially, Expert Parallelism (EP) for Mixture-of-Experts (MoE) layers with Expert Parallel Load Balancing (`EPLBConfig`) [vllm/config/parallel.py:64-105]() and elastic scaling [vllm/distributed/elastic_ep/elastic_execute.py:153-170](), Data Parallelism (DP) for independent request batches, and Pre-fill Context Parallelism (PCP) for splitting long prefill sequences.

For details, see [Parallelism Strategies](#9.1).

**Diagram: Parallelism Strategies and Configuration**

```mermaid
flowchart TD
    Config["ParallelConfig"] --> TP["tensor_parallel_size"]
    Config --> PP["pipeline_parallel_size"]
    Config --> EP["expert_parallelism / EPLBConfig"]
    Config --> DP["data_parallel_size"]
    Config --> PCP["prefill_context_parallel_size"]
    EP --> EPLB["EPLBModelState"]
    EP --> Elastic["ElasticEPScalingExecutor"]
```

Sources: [vllm/config/parallel.py:64-160](), [vllm/distributed/eplb/eplb_state.py:104-107](), [vllm/distributed/elastic_ep/elastic_execute.py:153-170]()

## Communication Infrastructure

Distributed communication relies on device communicators and standard backends such as NCCL, XCCL, and Gloo. The codebase implements specialized communicators (e.g., `PyNcclCommunicator`, `EplbCommunicator` subclasses) [vllm/distributed/device_communicators/pynccl.py](), [vllm/distributed/eplb/eplb_communicator.py:49-121](), custom all-reduce routines, symmetric memory (`symm_mem`), and all-to-all managers for MoE token dispatch and combine. Communication operations are also fused with GEMM and RMSNorm kernels during compilation passes.

For details, see [Communication Infrastructure](#9.2).

**Diagram: Communication Infrastructure Code Entities**

```mermaid
flowchart LR
    Base["EplbCommunicator"] --> Nccl["TorchDistNcclEplbCommunicator"]
    Base --> Gloo["TorchDistGlooStagedEplbCommunicator"]
    CommManager["All2AllManagerBase"] --> AgRs["AgRsAll2AllManager"]
    CommManager --> Pass["PassThroughAll2AllManager"]
```

Sources: [vllm/distributed/eplb/eplb_communicator.py:49-180](), [vllm/distributed/device_communicators/all2all.py:32-69]()

## Multi-Process Engine Management

Multi-process engine management coordinates distributed worker processes across multiple GPUs and nodes. It handles engine process spawning, Ray integration, request wave coordination, data parallel (DP) coordination, and load balancing across worker ranks.

For details, see [Multi-Process Engine Management](#9.3).

Sources: [vllm/distributed/parallel_state.py:8-23]()

## KV Cache Transfer and Disaggregated Serving

Disaggregated serving separates prefill and decode execution phases by transferring KV cache blocks between independent engine instances. The `NixlConnector` and other connector implementations handle asynchronous buffer transfers, side-channel handshakes (`VLLM_NIXL_SIDE_CHANNEL_PORT`), telemetry, and performance metrics (`NixlKVConnectorStats`) [docs/features/nixl_connector_usage.md:1-154](), [vllm/distributed/kv_transfer/kv_connector/v1/nixl/stats.py:25-46]().

For details, see [KV Cache Transfer and Disaggregated Serving](#9.4).

**Diagram: NIXL KV Transfer Architecture**

```mermaid
flowchart TD
    Producer["KVProducer"] -->|"NixlConnector"| SideChannel["VLLM_NIXL_SIDE_CHANNEL_PORT"]
    SideChannel --> Consumer["KVConsumer"]
    Producer --> Stats["NixlKVConnectorStats"]
```

Sources: [docs/features/nixl_connector_usage.md:1-154](), [vllm/distributed/kv_transfer/kv_connector/v1/nixl/stats.py:25-46]()

## KV Offloading and Tiering

To support large context windows and memory constraints, the KV offloading subsystem enables moving KV cache blocks between GPU memory, host CPU memory, and secondary storage tiers. This includes dedicated offloading connectors, schedulers, and eviction policies.

For details, see [KV Offloading and Tiering](#9.5).

Sources: [vllm/config/parallel.py:1-20]()

## Weight Transfer and RL Integration

For reinforcement learning (RLHF) and dynamic training workflows, vLLM provides weight transfer engines supporting NCCL, IPC, and sparse updates. These mechanisms allow hot-swapping model weights layer-by-layer without restarting the inference server.

For details, see [Weight Transfer and RL Integration](#9.6).

Sources: [vllm/distributed/elastic_ep/elastic_execute.py:80-123]()

## Summary

vLLM's distributed execution subsystem unifies parallel model execution, low-level device communication, multi-process orchestration, and disaggregated serving pipelines. 

For complete documentation on each sub-topic, refer to the child pages:
- [Parallelism Strategies](#9.1)
- [Communication Infrastructure](#9.2)
- [Multi-Process Engine Management](#9.3)
- [KV Cache Transfer and Disaggregated Serving](#9.4)
- [KV Offloading and Tiering](#9.5)
- [Weight Transfer and RL Integration](#9.6)

Sources: [vllm/distributed/parallel_state.py:8-23](), [vllm/config/parallel.py:148-160]()

---

