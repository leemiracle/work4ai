<!-- source: DeepWiki mcp.deepwiki.com · repo google/tunix · page 6 Experimental Distributed Orchestration · fetched 2026-11-28 -->

# Experimental Distributed Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/experimental/common/datatypes_test.py](tests/experimental/common/datatypes_test.py)
- [tests/experimental/common/rpc_utils_test.py](tests/experimental/common/rpc_utils_test.py)
- [tests/experimental/orchestrator/algorithm_adapter_test.py](tests/experimental/orchestrator/algorithm_adapter_test.py)
- [tests/experimental/orchestrator/batch_assembly_test.py](tests/experimental/orchestrator/batch_assembly_test.py)
- [tests/experimental/orchestrator/orchestrator_test.py](tests/experimental/orchestrator/orchestrator_test.py)
- [tests/experimental/orchestrator/rl_program_test.py](tests/experimental/orchestrator/rl_program_test.py)
- [tests/experimental/rollout/router_replay_end_to_end_test.py](tests/experimental/rollout/router_replay_end_to_end_test.py)
- [tunix/experimental/common/datatypes.py](tunix/experimental/common/datatypes.py)
- [tunix/experimental/common/rpc_utils.py](tunix/experimental/common/rpc_utils.py)
- [tunix/experimental/docs/orchestrator_plan_v2.md](tunix/experimental/docs/orchestrator_plan_v2.md)
- [tunix/experimental/examples/math_gsm8k_dist/run_gsm8k_dist_grpo.py](tunix/experimental/examples/math_gsm8k_dist/run_gsm8k_dist_grpo.py)
- [tunix/experimental/orchestrator/algorithm_adapter.py](tunix/experimental/orchestrator/algorithm_adapter.py)
- [tunix/experimental/orchestrator/batch_assembly.py](tunix/experimental/orchestrator/batch_assembly.py)
- [tunix/experimental/orchestrator/orchestrator.py](tunix/experimental/orchestrator/orchestrator.py)
- [tunix/experimental/orchestrator/rl_program.py](tunix/experimental/orchestrator/rl_program.py)
- [tunix/experimental/orchestrator/simple_orchestrator_nb.py](tunix/experimental/orchestrator/simple_orchestrator_nb.py)
- [tunix/experimental/worker/rollout_worker.py](tunix/experimental/worker/rollout_worker.py)

</details>



The `tunix/experimental` stack provides a disaggregated Orchestrator V2 architecture designed for distributed Reinforcement Learning training of Large Language Models. By decoupling the control-plane scheduling from heavy data-plane execution across heterogeneous worker nodes (such as TPU trainers and CPU rollout servers), the experimental stack achieves high TPU utilization, flexible batch assembly, low-latency rollout generation, and robust weight synchronization.

```mermaid
graph TD
    subgraph "Control Plane"
        A["ClusterOrchestrator"] -->|"supervises"| B["WorkerRegistry"]
        A -->|"runs"| C["StandardRLProgram"]
        C -->|"uses"| D["AlgorithmAdapter"]
    end
    subgraph "Data Plane Workers"
        C -->|"dispatches"| E["DistributedRLEngine"]
        E -->|"rpc"| F["TrainerWorker"]
        E -->|"rpc"| G["RolloutWorker"]
        E -->|"rpc"| H["InferenceWorker"]
    end
    
    classDef default stroke:#333,fill:#fff;
```
*Sources: tunix/experimental/orchestrator/orchestrator.py:42-70, tunix/experimental/orchestrator/rl_program.py:88-116*

---

## 6.1. Orchestrator V2 and RL Programs

The orchestrator subsystem coordinates cluster-wide operations through `ClusterOrchestrator`, which manages worker registration, lifecycle events, health monitoring, and startup validation. Multi-stage asynchronous workflows are executed via `StandardRLProgram`, driving concurrent stages for rollout dispatching, response polling, advantage critique, and streaming gradient accumulation.

Batch assembly is handled by `BatchAssembler` implementations (`SequencePackedBatchAssembler` and `PaddedBatchAssembler`), which structure unbatched `RLTrainerPayload` objects into packed 1D token sequences or padded 2D rectangular tensors.

For details, see [Orchestrator V2 and RL Programs](#6.1).

*Sources: tunix/experimental/orchestrator/orchestrator.py:42-70, tunix/experimental/orchestrator/rl_program.py:88-116, tunix/experimental/orchestrator/batch_assembly.py:84-111*

---

## 6.2. Distributed RL Engine and Workers

The `DistributedRLEngine` abstracts remote worker communication, routing training steps, rollout requests, and log-probability computations across worker instances. Worker roles are divided into `TrainerWorker` (backed by experimental `PeftTrainer` v2), `RolloutWorker`, and `InferenceWorker` (reference policy), communicating via gRPC remote execution wrappers.

For details, see [Distributed RL Engine and Workers](#6.2).

*Sources: tunix/experimental/orchestrator/distributed_rl_engine.py:1-50, tunix/experimental/worker/abstract_worker.py:1-40*

---

## 6.3. Rollout Adapters, Managers, and Collectors

The experimental rollout package provides sampler adapters (`vanilla`, `vLLM`, `inprocess_vllm`), rollout managers, and collectors. These components execute asynchronous episode loops, interact with task environments and agents, and convert generated text and tokens into standardized trajectory items.

For details, see [Rollout Adapters, Managers, and Collectors](#6.3).

*Sources: tunix/experimental/rollout/manager.py:1-50, tunix/experimental/worker/rollout_worker.py:60-99*

---

## 6.4. Weight Synchronization (Raiden)

Weight synchronization is managed by the `weight_sync` subsystem, which includes the Raiden synchronizer, coordinators, handlers, preloaders, and delegate mechanisms. These components push updated model parameters from the trainer workers to rollout and inference workers across the cluster.

For details, see [Weight Synchronization (Raiden)](#6.4).

*Sources: tunix/experimental/weight_sync/weight_sync.py:1-60*

---

## 6.5. Trajectory Storage and Queues

Trajectory management relies on core datatypes, formatters, in-memory and file-based stores, asynchronous writers, lineage tracking utilities, and the trajectory queue manager. These components coordinate asynchronous producer-consumer handoffs between rollout collection and training steps.

For details, see [Trajectory Storage and Queues](#6.5).

*Sources: tunix/experimental/common/datatypes.py:55-77, tunix/experimental/queue_manager/trajectory_queue_manager.py:1-50*

---

## 6.6. Distributed Runtime and Deployment

The distributed runtime package provides execution contexts, service discovery utilities, remote executors, and automated configuration generators for deploying workloads on Kubernetes, JobSet, and Pathways infrastructures.

For details, see [Distributed Runtime and Deployment](#6.6).

*Sources: tunix/experimental/distributed/runtime/context.py:1-40*

---

## 6.7. Distributed Example Workloads

The experimental stack includes end-to-end distributed example workloads such as the distributed GSM8K GRPO training script (`run_gsm8k_dist_grpo.py`), DeepSWE training demos, and remote-execution integration tests.

```mermaid
graph LR
    subgraph "Code Entity Space"
        CLI["run_gsm8k_dist_grpo.py"] -->|"instantiates"| Orch["ClusterOrchestrator"]
        Orch -->|"runs"| Prog["StandardRLProgram"]
        Prog -->|"uses"| Adap["GRPOAdapter"]
        Adap -->|"delegates"| Core["algo_core.grpo_loss_fn"]
    end
    
    classDef default stroke:#333,fill:#fff;
```
*Sources: tunix/experimental/examples/math_gsm8k_dist/run_gsm8k_dist_grpo.py:15-26, tunix/experimental/orchestrator/rl_program.py:88-116, tunix/experimental/orchestrator/algorithm_adapter.py:141-188*

For details, see [Distributed Example Workloads](#6.7).

*Sources: tunix/experimental/examples/math_gsm8k_dist/run_gsm8k_dist_grpo.py:15-58*

---

