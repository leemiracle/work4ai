<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-recipe · page 4 Training Infrastructure · fetched 2026-11-22 -->

# Training Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [async_flow/agent_loop/agent_loop.py](async_flow/agent_loop/agent_loop.py)
- [async_flow/agent_loop/single_turn_agent_loop.py](async_flow/agent_loop/single_turn_agent_loop.py)
- [async_flow/async_flow_trainer.py](async_flow/async_flow_trainer.py)
- [async_flow/config.py](async_flow/config.py)
- [async_flow/config/async_grpo.yaml](async_flow/config/async_grpo.yaml)
- [async_flow/utils/cluster_trace/log_parser.py](async_flow/utils/cluster_trace/log_parser.py)
- [async_flow/utils/cluster_trace/trace_logger.py](async_flow/utils/cluster_trace/trace_logger.py)
- [async_flow/vllm_rollout/vllm_async_server.py](async_flow/vllm_rollout/vllm_async_server.py)
- [async_flow/workers/actor_fwd_worker.py](async_flow/workers/actor_fwd_worker.py)
- [async_flow/workers/actor_train_worker.py](async_flow/workers/actor_train_worker.py)
- [dapo/config/dapo_megatron_trainer.yaml](dapo/config/dapo_megatron_trainer.yaml)
- [dapo/config/dapo_trainer.yaml](dapo/config/dapo_trainer.yaml)
- [dapo/dapo_ray_trainer.py](dapo/dapo_ray_trainer.py)
- [dapo/main_dapo.py](dapo/main_dapo.py)

</details>



The Training Infrastructure manages distributed execution of RL training workloads across GPU/NPU clusters. This layer sits between the fault recovery system and the training algorithms, orchestrating worker groups, model parallelism strategies, and generation infrastructure.

**Scope**: This page covers Ray-based resource management, parallelism strategy configuration, vLLM rollout system integration, memory optimization, and asynchronous training pipelines. For fault tolerance mechanisms that wrap this infrastructure, see [Fault Recovery System](#3). For specific training algorithms that use this infrastructure, see [Training Algorithms](#5).

## Architecture Overview

The training infrastructure consists of four major subsystems:

| Subsystem | Primary Classes | Purpose |
|-----------|----------------|---------|
| **Ray Orchestration** | `RayPPOTrainer`, `ResourcePoolManager`, `RayWorkerGroup`, `BaseTaskRunner` | Manages distributed worker lifecycle, resource allocation, and RPC orchestration. |
| **Model Parallelism** | `FSDPEngineConfig`, `MegatronConfig`, Ulysses sequence parallel | Distributes model parameters and computation across devices during training. |
| **vLLM Rollout** | `vLLMReplica`, `AsyncLLMServerManager`, `AgentLoopManager` | Handles efficient generation with separate parallelism from training. |
| **Async Pipelines** | `AsyncFlowAgentLoopManager`, `TransferQueue`, `AsyncWorkerMixin` | Decouples rollout from training using queues to hide communication/computation bubbles. |

```mermaid
graph TB
    subgraph "Training Infrastructure Layer"
        Trainer["RayPPOTrainer / RayDAPOTrainer<br/>(Orchestrator)"]
        RPM["ResourcePoolManager<br/>(Resource allocation)"]
        
        subgraph "Worker Groups"
            ActorWG["actor_rollout_wg<br/>(ActorRolloutRef role)"]
            CriticWG["critic_wg<br/>(Critic role)"]
            RefWG["ref_policy_wg<br/>(RefPolicy role)"]
        end
        
        subgraph "Rollout Infrastructure"
            AgentLoop["AgentLoopManager / AsyncFlowAgentLoopManager"]
            VLLMReplicas["vLLMReplica[]<br/>(generation servers)"]
        end
        
        subgraph "Async Flow (Optional)"
            TQ["TransferQueue<br/>(Experience Buffer)"]
            TrainWorker["ActorTrainWorker<br/>(Async Consumer)"]
        end
    end
    
    Trainer --> RPM
    Trainer --> ActorWG
    Trainer --> AgentLoop
    AgentLoop --> VLLMReplicas
    
    %% Async connections
    VLLMReplicas -.-> TQ
    TQ -.-> TrainWorker
```

**Trainer Initialization Flow**: The `BaseTaskRunner` coordinates initialization by adding worker roles (actor, critic, reward model) and initializing the `ResourcePoolManager` [dapo/main_dapo.py:52-73](). The trainer then calls `init_workers()` to instantiate the Ray actors [dapo/main_dapo.py:110]().

Sources: [dapo/main_dapo.py:38-112](), [dapo/dapo_ray_trainer.py:45-80]()

## Ray Orchestration and TaskRunners

The infrastructure uses a `TaskRunner` pattern to define the distributed topology. The `BaseTaskRunner` provides methods to add various worker roles to the Ray cluster.

- **DAPOTaskRunner**: Extends the base runner to swap the standard PPO trainer for `RayDAPOTrainer` [dapo/main_dapo.py:38-39]().
- **Resource Pools**: The `init_resource_pool_mgr` call sets up the hardware allocation for different roles [dapo/main_dapo.py:73]().
- **Worker Mapping**: The `role_worker_mapping` dictionary tracks which Ray actors belong to which RL role (Actor, Critic, etc.) [dapo/main_dapo.py:102]().

For details, see [Ray Orchestration](#4.1).

Sources: [dapo/main_dapo.py:52-112]()

## Model Parallelism Strategies

The framework supports multiple backends for distributing large models. These are configured via Hydra defaults and YAML files.

- **FSDP (Fully Sharded Data Parallel)**: The default for most recipes, providing sharded parameters and gradients. Used in the standard `dapo_trainer.yaml` [dapo/config/dapo_trainer.yaml:6]().
- **Megatron-LM**: Used for larger scale training with tensor and pipeline parallelism. Configured via `ppo_megatron_trainer` defaults [dapo/config/dapo_megatron_trainer.yaml:6]().
- **Hybrid Engine**: Allows the same worker group to switch between training (FSDP/Megatron) and rollout (vLLM) modes [async_flow/config/async_grpo.yaml:15]().

For details, see [Model Parallelism Strategies](#4.2).

Sources: [dapo/config/dapo_trainer.yaml:1-31](), [dapo/config/dapo_megatron_trainer.yaml:1-31](), [async_flow/config/async_grpo.yaml:14-20]()

## vLLM Rollout System

Rollouts are managed by an `AgentLoopManager` that interfaces with vLLM replicas. This system is designed to be highly concurrent and supports both single-turn and multi-turn interactions.

- **AsyncLLMServerManager**: Manages sticky sessions and request dispatching to vLLM servers [async_flow/agent_loop/agent_loop.py:57-62]().
- **Replica Management**: `vLLMReplica` instances wrap the vLLM engine, providing HTTP or RPC interfaces for generation [async_flow/vllm_rollout/vllm_async_server.py:100-110]().
- **Model Versioning**: In async flows, the rollout system tracks the `model_version` to handle staleness during training [async_flow/agent_loop/agent_loop.py:95-103]().

For details, see [vLLM Rollout System](#4.3).

Sources: [async_flow/agent_loop/agent_loop.py:57-135](), [async_flow/vllm_rollout/vllm_async_server.py:38-110]()

## Memory Optimizations

To handle large-scale RL training, several memory-saving techniques are integrated into the infrastructure:

- **Offloading**: Support for parameter and optimizer offloading to CPU in FSDP configurations [async_flow/config/async_grpo.yaml:23-24]().
- **Micro-batching**: Independent micro-batch sizes for training, rollout, and log-prob computation to maximize GPU utilization [async_flow/config/async_grpo.yaml:29-44]().
- **Activation Checkpointing**: Configurable to save memory during the backward pass.
- **Token Budgets**: `max_prompt_length` and `max_response_length` constraints to prevent OOM [async_flow/config/async_grpo.yaml:11-12]().

For details, see [Memory Optimizations](#4.4).

Sources: [async_flow/config/async_grpo.yaml:10-60]()

## Async Training Pipelines

The `async_flow` recipes introduce a decoupled architecture where generation and training happen concurrently, mediated by a `TransferQueue`.

```mermaid
graph LR
    subgraph "Rollout Phase"
        AgentLoop["AsyncFlowAgentLoopManager"]
        VLLM["vLLM Replicas"]
    end
    
    subgraph "Data Buffer"
        TQ["TransferQueue<br/>(experience_topic)"]
    end
    
    subgraph "Training Phase"
        TrainWorker["ActorTrainWorker"]
        Opt["Optimizer Step"]
    end
    
    AgentLoop --> VLLM
    VLLM -->|"Push Experience"| TQ
    TQ -->|"Fetch Mini-batch"| TrainWorker
    TrainWorker --> Opt
    Opt -->|"Update Version"| TrainWorker
```

- **Staleness Control**: The `staleness` parameter defines how many versions the rollout model can lag behind the training model [async_flow/config/async_grpo.yaml:89]().
- **TransferQueue (TQ)**: A high-performance queue that stores experience tuples (prompts, responses, rewards, log-probs) [async_flow/workers/actor_train_worker.py:52-66]().
- **ActorTrainWorker**: A specialized worker that inherits from `ActorRolloutRefWorker` and `AsyncWorkerMixin` to consume data from TQ and execute optimization steps [async_flow/workers/actor_train_worker.py:39-48]().

For details, see [Async Training Pipelines](#4.5).

Sources: [async_flow/workers/actor_train_worker.py:39-128](), [async_flow/config/async_grpo.yaml:86-94](), [async_flow/agent_loop/agent_loop.py:163-180]()

---

