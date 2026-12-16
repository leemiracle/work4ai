<!-- source: DeepWiki mcp.deepwiki.com · repo vllm-project/vllm · page 9 Distributed Execution · fetched 2026-11-22 -->

# Distributed Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/distributed/test_elastic_ep.py](tests/distributed/test_elastic_ep.py)
- [tests/distributed/test_eplb_algo.py](tests/distributed/test_eplb_algo.py)
- [tests/distributed/test_eplb_execute.py](tests/distributed/test_eplb_execute.py)
- [tests/distributed/test_eplb_extension_hooks.py](tests/distributed/test_eplb_extension_hooks.py)
- [tests/distributed/test_eplb_migration_scheduler.py](tests/distributed/test_eplb_migration_scheduler.py)
- [tests/distributed/test_eplb_utils.py](tests/distributed/test_eplb_utils.py)
- [tests/v1/attention/test_mla_context_chunks.py](tests/v1/attention/test_mla_context_chunks.py)
- [vllm/config/parallel.py](vllm/config/parallel.py)
- [vllm/distributed/elastic_ep/elastic_execute.py](vllm/distributed/elastic_ep/elastic_execute.py)
- [vllm/distributed/elastic_ep/elastic_state.py](vllm/distributed/elastic_ep/elastic_state.py)
- [vllm/distributed/eplb/async_worker.py](vllm/distributed/eplb/async_worker.py)
- [vllm/distributed/eplb/eplb_communicator.py](vllm/distributed/eplb/eplb_communicator.py)
- [vllm/distributed/eplb/eplb_state.py](vllm/distributed/eplb/eplb_state.py)
- [vllm/distributed/eplb/eplb_utils.py](vllm/distributed/eplb/eplb_utils.py)
- [vllm/distributed/eplb/policy/__init__.py](vllm/distributed/eplb/policy/__init__.py)
- [vllm/distributed/eplb/policy/abstract.py](vllm/distributed/eplb/policy/abstract.py)
- [vllm/distributed/eplb/policy/default.py](vllm/distributed/eplb/policy/default.py)
- [vllm/distributed/eplb/rebalance_execute.py](vllm/distributed/eplb/rebalance_execute.py)
- [vllm/distributed/nixl_utils.py](vllm/distributed/nixl_utils.py)
- [vllm/entrypoints/serve/elastic_ep/api_router.py](vllm/entrypoints/serve/elastic_ep/api_router.py)

</details>



## Purpose and Scope

This page introduces vLLM’s distributed execution topics: parallel execution, communication, engine coordination, KV cache movement and offloading, and weight transfer. It is a parent page; use the linked child pages for implementation details. The visible configuration defines executor and data-parallel backend choices, and the distributed code includes mechanisms for expert-parallel reconfiguration and expert-weight transfers. [vllm/config/parallel.py:44-51](), [vllm/distributed/elastic_ep/elastic_state.py:67-87](), [vllm/distributed/eplb/eplb_communicator.py:49-77]()

Sources: [vllm/config/parallel.py:44-51](), [vllm/distributed/elastic_ep/elastic_state.py:67-87](), [vllm/distributed/eplb/eplb_communicator.py:49-77]()

**Diagram: Distributed Execution Topics and Code Entities**

```mermaid
flowchart TD
    Dist["DistributedExecution"] --> Parallel["ParallelConfig"]
    Dist --> Engine["DPEngineCoreProc"]
    Dist --> EPLB["EplbModelState"]
    Dist --> Transfer["EplbCommunicator"]
    Engine --> Scale["ElasticEPScalingState"]
    EPLB --> Rebalance["transfer_layer"]
    Transfer --> Backend["TorchDistNcclEplbCommunicator"]
```

Sources: [vllm/config/parallel.py:170-185](), [vllm/distributed/elastic_ep/elastic_state.py:19-24](), [vllm/distributed/elastic_ep/elastic_state.py:67-87](), [vllm/distributed/eplb/eplb_state.py:76-80](), [vllm/distributed/eplb/eplb_communicator.py:49-77](), [vllm/distributed/eplb/eplb_communicator.py:122-133](), [vllm/distributed/eplb/rebalance_execute.py:29-59]()

## Parallelism Strategies

`ParallelConfig` is the configuration entry point for distributed execution. The available configuration types include executor backend choices and all-to-all backend choices; expert parallel load balancing has its own `EPLBConfig`. The distributed implementation also maintains expert mappings and supports an elastic EP scaling executor. [vllm/config/parallel.py:44-70](), [vllm/config/parallel.py:170-185](), [vllm/distributed/eplb/eplb_state.py:76-104](), [vllm/distributed/elastic_ep/elastic_execute.py:153-175]()

For details, see [Parallelism Strategies](#9.1).

**Diagram: Parallelism Configuration and Expert-Parallel Entities**

```mermaid
flowchart TD
    Config["ParallelConfig"] --> ExecutorBackend["DistributedExecutorBackend"]
    Config --> All2All["All2AllBackend"]
    Config --> EPLBConfigNode["EPLBConfig"]
    EPLBConfigNode --> State["EplbModelState"]
    Config --> Elastic["ElasticEPScalingExecutor"]
    State --> Mapping["physical_to_logical_map"]
```

Sources: [vllm/config/parallel.py:44-70](), [vllm/config/parallel.py:170-185](), [vllm/distributed/eplb/eplb_state.py:76-104](), [vllm/distributed/elastic_ep/elastic_execute.py:153-175]()

## Communication Infrastructure

Communication connects distributed execution paths, including expert-weight transfers during load balancing. The `EplbCommunicator` abstraction exposes send, receive, and execute operations; visible implementations include a Torch distributed NCCL communicator and a Gloo communicator with CPU staging. `ParallelConfig` also declares all-to-all backend options for expert-parallel communication. [vllm/distributed/eplb/eplb_communicator.py:49-77](), [vllm/distributed/eplb/eplb_communicator.py:122-180](), [vllm/config/parallel.py:53-70]()

For details, see [Communication Infrastructure](#9.2).

**Diagram: Communication Names Mapped to Implementations**

```mermaid
flowchart LR
    Interface["EplbCommunicator"] --> Nccl["TorchDistNcclEplbCommunicator"]
    Interface --> Gloo["TorchDistGlooStagedEplbCommunicator"]
    Nccl --> Execute["batch_isend_irecv"]
    Gloo --> Staging["CPU staging"]
    Config["All2AllBackend"] --> Dispatch["Expert-parallel all-to-all choices"]
```

Sources: [vllm/distributed/eplb/eplb_communicator.py:49-77](), [vllm/distributed/eplb/eplb_communicator.py:122-180](), [vllm/config/parallel.py:53-70]()

## Multi-Process Engine Management

The configuration names `ray`, `mp`, `uni`, and `external_launcher` as distributed executor backends, and `ray` and `mp` as data-parallel backends. For elastic EP scaling, `ElasticEPScalingState` coordinates a model executor and `DPEngineCoreProc` through explicit scale-up and scale-down states. [vllm/config/parallel.py:44-46](), [vllm/config/parallel.py:59-64](), [vllm/distributed/elastic_ep/elastic_state.py:19-24](), [vllm/distributed/elastic_ep/elastic_state.py:35-76]()

For details, see [Multi-Process Engine Management](#9.3).

Sources: [vllm/config/parallel.py:44-46](), [vllm/config/parallel.py:59-64](), [vllm/distributed/elastic_ep/elastic_state.py:19-24](), [vllm/distributed/elastic_ep/elastic_state.py:35-76]()

## KV Cache Transfer and Disaggregated Serving

KV cache transfer and disaggregated serving are covered in the child page for this topic. The provided code excerpts establish related distributed configuration and execution context, but do not include the KV connector implementations. [vllm/config/parallel.py:44-70](), [vllm/distributed/elastic_ep/elastic_state.py:67-87]()

For details, see [KV Cache Transfer and Disaggregated Serving](#9.4).

Sources: [vllm/config/parallel.py:44-70](), [vllm/distributed/elastic_ep/elastic_state.py:67-87]()

## KV Offloading and Tiering

KV offloading and tiering are covered in the child page for this topic. The provided code excerpts do not include the offloading connector, scheduler, or tier backends.

For details, see [KV Offloading and Tiering](#9.5).

Sources: [vllm/config/parallel.py:1-22]()

## Weight Transfer and RL Integration

The provided distributed code includes expert-weight transfer as part of EPLB: `EplbCommunicator` defines transfer operations, and `transfer_layer` is used by the asynchronous EPLB worker to move expert weights. Weight-transfer engines and RL workflows are covered separately in the child page. [vllm/distributed/eplb/eplb_communicator.py:49-77](), [vllm/distributed/eplb/rebalance_execute.py:3-5](), [vllm/distributed/eplb/async_worker.py:141-177]()

For details, see [Weight Transfer and RL Integration](#9.6).

Sources: [vllm/distributed/eplb/eplb_communicator.py:49-77](), [vllm/distributed/eplb/rebalance_execute.py:3-5](), [vllm/distributed/eplb/async_worker.py:141-177]()

## Summary

Distributed execution brings together parallelism configuration, communication mechanisms, process and rank coordination, and data movement. The child pages provide the detailed treatment of each area.

For complete documentation on each sub-topic, refer to the child pages:

- [Parallelism Strategies](#9.1)
- [Communication Infrastructure](#9.2)
- [Multi-Process Engine Management](#9.3)
- [KV Cache Transfer and Disaggregated Serving](#9.4)
- [KV Offloading and Tiering](#9.5)
- [Weight Transfer and RL Integration](#9.6)

Sources: [vllm/config/parallel.py:44-70](), [vllm/distributed/elastic_ep/elastic_state.py:67-87](), [vllm/distributed/eplb/eplb_communicator.py:49-77](), [vllm/distributed/eplb/async_worker.py:141-177]()

---

