<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/slime · page 10 Usage Workflows · fetched 2026-11-13 -->

# Usage Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/get_started/usage.md](docs/en/get_started/usage.md)
- [docs/zh/get_started/usage.md](docs/zh/get_started/usage.md)
- [tests/test_megatron_argument_validation.py](tests/test_megatron_argument_validation.py)

</details>



This page documents common operational workflows for running slime training jobs. It covers the execution flow of the main entry points (`train.py` and `train_async.py`), cluster resource allocation, memory management strategies, evaluation patterns, and distributed resource orchestration. For configuration details, see [Configuration System](#4). For customization hooks, see [Customization and Extension](#13).

Sources: [docs/en/get_started/usage.md:1-25](), [train.py:1-10]()

## Synchronous Training Workflow

The standard synchronous training workflow is implemented in `train.py` [train.py:9-99](). This workflow follows a strict sequential pattern: rollout generation → training → weight update → evaluation, with explicit synchronization points using `ray.get()`.

For deep technical details on `train.py` execution, the rollout-train loop, and checkpoint management, see [Synchronous Training Workflow](#10.1).

### Execution Flow

The `train` function [train.py:9-99]() orchestrates the entire lifecycle:

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserScript["Synchronous Training Script"]
        PlacementGroupMgr["Placement Group Manager"]
        RolloutManager["Rollout Engine"]
        ActorGroup["Actor Training Group"]
    end

    subgraph "Code Entity Space"
        TrainFunc["train.py:train"]
        PG["slime/ray/placement_group.py:create_placement_groups"]
        RM["slime/ray/actor_group.py:RolloutManager"]
        Actor["slime/ray/actor_group.py:RayTrainGroup"]
    end

    UserScript --> TrainFunc
    PlacementGroupMgr --> PG
    RolloutManager --> RM
    ActorGroup --> Actor

    TrainFunc --> PG
    PG --> RM
    PG --> Actor
```
Title: "Synchronous Execution Mapping"

Sources: [train.py:9-99](), [slime/ray/placement_group.py:120-137](), [slime/ray/placement_group.py:186-215]()

## Asynchronous Training Workflow

The asynchronous workflow in `train_async.py` overlaps the next rollout's generation with the current training step to maximize GPU utilization. This is achieved by using a background worker pattern, specifically the `AsyncRolloutWorker` [slime/rollout/fully_async_rollout.py:83-100]() which continuously consumes samples from the data buffer and runs generation tasks. This worker keeps a fixed pool of in-flight trajectories across rollout boundaries, preventing the next training step from waiting for the slowest sample [slime/rollout/fully_async_rollout.py:1-27]().

For details on `train_async.py` pipelining, fully async rollouts, and background worker patterns, see [Asynchronous Training Workflow](#10.2).

### Execution Pipeline

The script manages a pipeline of future references to ensure that the Megatron training backend remains saturated while inference generation occurs in parallel [train_async.py:10-81](). Asynchronous training requires separate GPU pools (`args.colocate` set to false) [train_async.py:11]() to avoid memory contention between training and rollout engines.

```mermaid
graph TD
    subgraph "Natural Language Space"
        DataBuffer["Data Buffer"]
        Worker["Async Rollout Worker"]
        InferenceEngine["SGLang Inference Engine"]
        TrainingLoop["Megatron Training Loop"]
    end

    subgraph "Code Entity Space"
        DB["slime.data.transport"]
        AW["slime.rollout.fully_async_rollout:AsyncRolloutWorker"]
        SGL["slime.backends.sglang_utils.sglang_engine:SGLangEngine"]
        Train["train_async.py"]
    end

    DataBuffer --> DB
    Worker --> AW
    InferenceEngine --> SGL
    TrainingLoop --> Train

    DB -->|"get_samples()"| AW
    AW -->|"generate_and_rm_group()"| SGL
    AW -->|"output_queue"| Train
```
Title: "Async Rollout Pipeline Mapping"

Sources: [train_async.py:10-81](), [train_async.py:11](), [slime/rollout/fully_async_rollout.py:1-27](), [slime/rollout/fully_async_rollout.py:41](), [slime/rollout/fully_async_rollout.py:66-67](), [slime/rollout/fully_async_rollout.py:83-100](), [slime/rollout/fully_async_rollout.py:97](), [slime/rollout/fully_async_rollout.py:106](), [slime/rollout/fully_async_rollout.py:164-165]()

## Multi-Node Distributed Deployment

Multi-node deployments use Ray's cluster mode and placement groups to partition compute resources across machines. Cluster resource allocation is governed by CLI parameters such as `--actor-num-nodes`, `--actor-num-gpus-per-node`, `--rollout-num-gpus`, and `--rollout-num-gpus-per-engine` [docs/en/get_started/usage.md:17-24](). The `--colocate` flag can be used to enable co-located training and inference, where training and inference share GPUs, or extra GPUs can be allocated for rollout-only resources [docs/en/get_started/usage.md:28-32]().

For comprehensive guides on Ray cluster setup, multi-node job submission, and hardware topologies, see [Multi-Node Distributed Deployment](#10.3).

### Ray Resource Allocation and Code Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        Driver["Training Driver and Controller"]
        TrainingNode["Training Node Megatron"]
        RolloutNode["Rollout Node SGLang"]
    end

    subgraph "Code Entity Space"
        DriverCode["train.py:train"]
        PG["slime/ray/placement_group.py:create_placement_groups"]
        A0["slime/ray/train_actor.py:MegatronTrainRayActor"]
        RM["slime/ray/actor_group.py:RolloutManager"]
        SGL["slime/backends/sglang_utils/sglang_engine.py:SGLangEngine"]
    end

    Driver --> DriverCode
    TrainingNode --> A0
    RolloutNode --> RM
    RolloutNode --> SGL

    DriverCode --> PG
    PG --> A0
    PG --> RM
```
Title: "Distributed Resource Allocation Bridge"

Sources: [docs/en/get_started/usage.md:16-25](), [docs/en/get_started/usage.md:28-32](), [slime/ray/placement_group.py:120-137](), [slime/ray/actor_group.py:107-129](), [train.py:9-15]()

## Memory Management and Offloading

slime provides memory offloading mechanisms to support colocated training and inference on constrained hardware. Control logic such as `offload_train` handles swapping weights to CPU memory using `torch_memory_saver` hooks [slime/ray/actor_group.py:73-94]() and releasing GPU cache fragmentation [slime/ray/train_actor.py:96-102](). This is particularly relevant when using the `--colocate` flag, which allows training and inference to share GPUs [docs/en/get_started/usage.md:28-32]().

For details on offload/onload cycles, colocated optimizations, and `ReloadableProcessGroup`, see [Memory Management and Offloading](#10.4).

Sources: [train.py:39-47](), [slime/ray/actor_group.py:73-94](), [slime/ray/train_actor.py:96-102](), [docs/en/get_started/usage.md:28-32]()

## Evaluation Workflows

Evaluation tasks can be executed periodically based on `eval_interval` steps or run standalone when rollout counts are set to zero [train.py:36-91](). The evaluation process can be customized by providing a path to a custom evaluation function via `--eval-function-path`.

For configuration details regarding `eval-interval`, custom `eval-function-path`, and multi-task evaluation setups, see [Evaluation Workflows](#10.5).

Sources: [train.py:36-91](), [slime/utils/misc.py:6]()

## WandB Integration and Logging

Metrics tracking combines training loss from Megatron actors with inference-side generation stats, initialized via driver logging and rank-specific process groups [train.py:15](), [slime/ray/train_actor.py:47-73](). This integration provides comprehensive observability into the training process.

For details on WandB initialization, metric namespaces, OpenMetrics, and performance observability, see [WandB Integration and Logging](#10.6).

Sources: [train.py:15](), [slime/ray/train_actor.py:47-73]()

---

