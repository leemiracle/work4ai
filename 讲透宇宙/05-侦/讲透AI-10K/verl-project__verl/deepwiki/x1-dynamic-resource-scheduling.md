<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl · extra page Dynamic Resource Scheduling · fetched 2026-11-19 -->

# Dynamic Resource Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/single_controller/test_data_transfer.py](tests/single_controller/test_data_transfer.py)
- [tests/single_controller/test_device_mesh_register.py](tests/single_controller/test_device_mesh_register.py)
- [tests/single_controller/test_high_level_scheduling_api.py](tests/single_controller/test_high_level_scheduling_api.py)
- [tests/single_controller/test_ray_collectives.py](tests/single_controller/test_ray_collectives.py)
- [tests/single_controller/test_split_resource_pool.py](tests/single_controller/test_split_resource_pool.py)
- [verl/experimental/fully_async_policy/detach_utils.py](verl/experimental/fully_async_policy/detach_utils.py)
- [verl/experimental/fully_async_policy/fully_async_main.py](verl/experimental/fully_async_policy/fully_async_main.py)
- [verl/experimental/fully_async_policy/fully_async_rollouter.py](verl/experimental/fully_async_policy/fully_async_rollouter.py)
- [verl/experimental/fully_async_policy/fully_async_trainer.py](verl/experimental/fully_async_policy/fully_async_trainer.py)
- [verl/experimental/one_step_off_policy/main_ppo.py](verl/experimental/one_step_off_policy/main_ppo.py)
- [verl/experimental/one_step_off_policy/ray_trainer.py](verl/experimental/one_step_off_policy/ray_trainer.py)
- [verl/experimental/separation/engine_workers.py](verl/experimental/separation/engine_workers.py)
- [verl/experimental/separation/ray_trainer.py](verl/experimental/separation/ray_trainer.py)
- [verl/experimental/separation/utils.py](verl/experimental/separation/utils.py)
- [verl/trainer/ppo/utils.py](verl/trainer/ppo/utils.py)

</details>



Dynamic Resource Scheduling is a specialized component of the **Fully Async Policy Training** system in `verl`. It enables a flexible resource allocation strategy where GPUs primarily assigned to training (Trainer-node GPUs) can participate in rollout generation during their idle periods. This system maximizes hardware utilization by bridging the gap between disaggregated resources, ensuring that the expensive training infrastructure does not remain idle while the Rollouter is bottlenecked by long-tail generation tasks [verl/experimental/fully_async_policy/fully_async_trainer.py:152-156]().

Sources: [verl/experimental/fully_async_policy/fully_async_trainer.py:152-156]()

---

### System Architecture and Code Entities

The dynamic resource scheduling system operates within the `FullyAsyncTrainer` and `FullyAsyncRollouter` framework. It utilizes a hybrid deployment mode where trainer workers are equipped with a dormant rollout engine that can be activated by a central controller. When `use_dynamic_resource_scheduling` is enabled, the system automatically assigns the `Role.ActorRollout` to trainer workers [verl/experimental/fully_async_policy/fully_async_trainer.py:152-156]().

#### Natural Language to Code Entity Mapping: Orchestration

| Concept | Code Entity | Role |
|:---|:---|:---|
| **Dynamic Controller** | `DynamicScheduleContext` | Logic for deciding when to add/remove hybrid resources [verl/experimental/fully_async_policy/fully_async_trainer.py:32]() |
| **Hybrid Worker** | `Role.ActorRollout` | Trainer workers that also host a rollout replica [verl/experimental/fully_async_policy/fully_async_trainer.py:152-156]() |
| **Server Manager** | `FullyAsyncLLMServerManager` | Manages the lifecycle (add/remove) of hybrid replicas [verl/experimental/fully_async_policy/fully_async_rollouter.py:54-73]() |
| **Load Balancer** | `GlobalRequestLoadBalancer` | Atomically registers/unregisters hybrid actors in the inference pool [verl/experimental/fully_async_policy/fully_async_rollouter.py:68-70]() |

Sources: [verl/experimental/fully_async_policy/fully_async_trainer.py:32](), [verl/experimental/fully_async_policy/fully_async_trainer.py:152-156](), [verl/experimental/fully_async_policy/fully_async_rollouter.py:54-73]()

#### Diagram: Code Entity Architecture Mapping
```mermaid
graph TD
    subgraph "CodeEntitySpace"
        FAT["FullyAsyncTrainer"] --> DSC["DynamicScheduleContext"]
        FAT --> FAR["FullyAsyncRollouter"]
        FAR --> FALM["FullyAsyncLLMServerManager"]
        FALM --> RR["RolloutReplica"]
    end
    subgraph "NaturalLanguageSpace"
        DSC -.->|"Dynamic Controller"| A["Decides resource additions"]
        FALM -.->|"Server Manager"| B["Manages hybrid and standalone replicas"]
        RR -.->|"Hybrid Worker"| C["ActorRollout instance"]
    end
```
Sources: [verl/experimental/fully_async_policy/fully_async_trainer.py:32](), [verl/experimental/fully_async_policy/fully_async_trainer.py:152-156](), [verl/experimental/fully_async_policy/fully_async_rollouter.py:47-73]()

---

### Resource State Transitions

The following diagram illustrates how a Trainer GPU transitions into a Rollout role using the `DynamicScheduleContext`.

```mermaid
graph TD
    subgraph "Trainer_Node_Hybrid_GPU"
        A["TrainingState"] -- "TrainerIdleQueueEmpty" --> B["DynamicScheduleContext.step"]
        B -- "PolicyAddReplicas" --> C["RolloutState"]
        C -- "TrainingThresholdMet" --> D["DynamicScheduleContext.step"]
        D -- "PolicyRemoveReplicas" --> A
    end

    subgraph "Control_Flow"
        B -- "RPCAddReplicas" --> E["FullyAsyncLLMServerManager"]
        E -- "BatchAddServers" --> F["GlobalRequestLoadBalancer"]
        D -- "RPCRemoveReplicas" --> E
        E -- "BatchRemoveServers" --> F
    end
```
Sources: [verl/experimental/fully_async_policy/fully_async_trainer.py:152-156](), [verl/experimental/fully_async_policy/fully_async_rollouter.py:54-144]()

---

### Implementation Details

#### DynamicScheduleContext
The `DynamicScheduleContext` is instantiated within the `FullyAsyncTrainer` if `use_dynamic_resource_scheduling` is enabled [verl/experimental/fully_async_policy/fully_async_trainer.py:152-154](). It monitors the `MessageQueue` and the trainer's internal state to invoke pluggable scheduling policies [verl/experimental/fully_async_policy/fully_async_trainer.py:32]().

Key methods include:
- `step()`: Evaluates the current system state (queue size, staleness) and triggers resource adjustments via the `FullyAsyncRollouter` [verl/experimental/fully_async_policy/fully_async_trainer.py:32]().
- `add_replicas()` / `remove_replicas()`: Asynchronous wrappers that call the `FullyAsyncRollouter` to register or unregister hybrid GPUs from the inference load balancer [verl/experimental/fully_async_policy/fully_async_rollouter.py:144-144]().

#### FullyAsyncLLMServerManager
This class extends the standard `LLMServerManager` to handle two distinct sets of replicas [verl/experimental/fully_async_policy/fully_async_rollouter.py:54-56]():
1. **Standalone Replicas**: Dedicated rollout GPUs that are always active. During initialization, if `standalone_gpu_memory_utilization` is set, the manager temporarily overrides the global utilization to allow standalone replicas to use more memory (e.g., 0.85) than hybrid replicas [verl/experimental/fully_async_policy/fully_async_rollouter.py:115-129]().
2. **Hybrid Replicas**: Trainer GPUs that are registered but "sleeping" until the `DynamicScheduleContext` activates them [verl/experimental/fully_async_policy/fully_async_rollouter.py:64-67]().

To optimize affinity, hybrid actors are assigned the lowest-numbered Ray placement group bundles, co-locating them with the training engine [verl/experimental/fully_async_policy/fully_async_rollouter.py:78-85]().

Sources: [verl/experimental/fully_async_policy/fully_async_trainer.py:32](), [verl/experimental/fully_async_policy/fully_async_trainer.py:152-154](), [verl/experimental/fully_async_policy/fully_async_rollouter.py:54-144]()

---

### Pluggable Scheduling Policies

The system supports multiple policies defined in the configuration. These policies determine the `target_hybrid_count` (how many trainer GPUs should help with rollout).

| Policy Name | Description | Logic |
|:---|:---|:---|
| `default` | Dynamic adjustment | Increases hybrid count when the queue is low; decreases when training is ready. |
| `static_fully_async` | Fixed allocation | Maintains a constant number of hybrid replicas throughout the run. |
| `fixed_ratio` | Proportional | Sets hybrid count based on a fixed ratio of available trainer resources. |

Sources: [verl/experimental/fully_async_policy/fully_async_trainer.py:32]()

---

### Data Flow and GPU Utilization Metrics

The system tracks specific metrics to measure the effectiveness of dynamic scheduling, aggregated by the `MetricsAggregator` [verl/experimental/fully_async_policy/detach_utils.py:28-31]() and `assemble_batch_from_rollout_samples` [verl/experimental/fully_async_policy/detach_utils.py:84-176]().

#### Diagram: Dynamic Scheduling Sequence Data Flow
```mermaid
sequenceDiagram
    participant T as "FullyAsyncTrainer"
    participant DSC as "DynamicScheduleContext"
    participant R as "FullyAsyncRollouter"
    participant ALM as "FullyAsyncLLMServerManager"
    participant LB as "GlobalRequestLoadBalancer"

    T->>DSC: "step(queue_status)"
    Note over DSC: "EvaluatePolicy"
    DSC->>R: "add_replicas(hybrid_ids)"
    R->>ALM: "add_replicas(hybrid_ids)"
    ALM->>LB: "batch_add_servers(addresses)"
    Note over LB: "HybridGPUsNowReceivingInferenceRequests"
    LB-->>T: "SamplesFlowToMessageQueue"
```
Sources: [verl/experimental/fully_async_policy/fully_async_trainer.py:32](), [verl/experimental/fully_async_policy/fully_async_trainer.py:160-162](), [verl/experimental/fully_async_policy/fully_async_rollouter.py:54-144](), [verl/experimental/fully_async_policy/detach_utils.py:84-176]()

---

### Configuration Parameters

Dynamic scheduling is configured under the `async_training` and `actor_rollout_ref.rollout` blocks.

| Parameter | Type | Default | Description |
|:---|:---|:---|:---|
| `async_training.use_dynamic_resource_scheduling` | bool | `False` | Enables the dynamic controller [verl/experimental/fully_async_policy/fully_async_trainer.py:152-154](). |
| `actor_rollout_ref.rollout.standalone_gpu_memory_utilization` | float | `None` | Allows dedicated rollout GPUs to use higher memory than hybrid GPUs [verl/experimental/fully_async_policy/fully_async_rollouter.py:115-117](). |
| `async_training.trigger_parameter_sync_step` | int | - | Frequency of weight updates from Trainer to Rollouter [verl/experimental/fully_async_policy/fully_async_trainer.py:146-146](). |
| `async_training.require_batches` | int | - | Number of PPO mini-batches the trainer fetches before training [verl/experimental/fully_async_policy/fully_async_trainer.py:158-158](). |

Sources: [verl/experimental/fully_async_policy/fully_async_trainer.py:146-158](), [verl/experimental/fully_async_policy/fully_async_rollouter.py:115-129]()

---

