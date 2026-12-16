<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-recipe · page 13 Glossary · fetched 2026-11-22 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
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
- [dynamo/README.md](dynamo/README.md)
- [dynamo/REQUIRED_VERL.txt](dynamo/REQUIRED_VERL.txt)
- [dynamo/assets/kv_aware_router_interval100.png](dynamo/assets/kv_aware_router_interval100.png)
- [dynamo/assets/thunderagent_full_step_throughput.png](dynamo/assets/thunderagent_full_step_throughput.png)
- [dynamo/assets/thunderagent_rollout_throughput.png](dynamo/assets/thunderagent_rollout_throughput.png)
- [dynamo/assets/thunderagent_speedup.png](dynamo/assets/thunderagent_speedup.png)
- [dynamo/config/dynamo_trainer.yaml](dynamo/config/dynamo_trainer.yaml)
- [dynamo/dynamo_agent_loop.py](dynamo/dynamo_agent_loop.py)
- [dynamo/dynamo_thunderagent.py](dynamo/dynamo_thunderagent.py)
- [dynamo/main_dynamo.py](dynamo/main_dynamo.py)
- [dynamo/register.py](dynamo/register.py)
- [nemo_gym/README.rst](nemo_gym/README.rst)
- [nemo_gym/REQUIRED_VERL.txt](nemo_gym/REQUIRED_VERL.txt)
- [nemo_gym/agent_loop.py](nemo_gym/agent_loop.py)
- [nemo_gym/config.env.example](nemo_gym/config.env.example)
- [nemo_gym/dataset.py](nemo_gym/dataset.py)
- [nemo_gym/replica.py](nemo_gym/replica.py)
- [nemo_gym/server_patch.py](nemo_gym/server_patch.py)
- [nemo_gym/submit_math.sh](nemo_gym/submit_math.sh)
- [nemo_gym/submit_multienv.sh](nemo_gym/submit_multienv.sh)
- [nemo_gym/submit_workplace.sh](nemo_gym/submit_workplace.sh)
- [prime/config/prime_trainer.yaml](prime/config/prime_trainer.yaml)
- [prime/prime_dp_rm.py](prime/prime_dp_rm.py)
- [prime/prime_fsdp_workers.py](prime/prime_fsdp_workers.py)
- [prime/prime_ray_trainer.py](prime/prime_ray_trainer.py)
- [qat/README.md](qat/README.md)
- [qat/config/dapo_qat_trainer.yaml](qat/config/dapo_qat_trainer.yaml)
- [qat/img/image4.png](qat/img/image4.png)
- [qat/img/image5.png](qat/img/image5.png)
- [qat/run_qwen3_30b_w4a16.sh](qat/run_qwen3_30b_w4a16.sh)
- [qat/run_qwen3_30b_w4a16_FFN_only.sh](qat/run_qwen3_30b_w4a16_FFN_only.sh)
- [specRL/histoSpec/README.md](specRL/histoSpec/README.md)
- [specRL/histoSpec/cache_manager.py](specRL/histoSpec/cache_manager.py)
- [specRL/histoSpec/config/specRL_trainer.yaml](specRL/histoSpec/config/specRL_trainer.yaml)
- [specRL/histoSpec/fsdp_workers.py](specRL/histoSpec/fsdp_workers.py)
- [specRL/histoSpec/main_ppo.py](specRL/histoSpec/main_ppo.py)
- [specRL/histoSpec/vllm_plugin/__init__.py](specRL/histoSpec/vllm_plugin/__init__.py)
- [specRL/histoSpec/vllm_plugin/patch.py](specRL/histoSpec/vllm_plugin/patch.py)
- [specRL/histoSpec/vllm_plugin/patch_utils.py](specRL/histoSpec/vllm_plugin/patch_utils.py)
- [specRL/histoSpec/vllm_plugin/v0_10_0/__init__.py](specRL/histoSpec/vllm_plugin/v0_10_0/__init__.py)
- [spo/README.md](spo/README.md)
- [spo/agent_loop/__init__.py](spo/agent_loop/__init__.py)
- [spo/agent_loop/spo_agent_loop.py](spo/agent_loop/spo_agent_loop.py)
- [spo/agent_loop/spo_tool_agent_loop.py](spo/agent_loop/spo_tool_agent_loop.py)
- [spo/config/spo_agent.yaml](spo/config/spo_agent.yaml)
- [spo/config/spo_trainer.yaml](spo/config/spo_trainer.yaml)
- [spo/environment.yml](spo/environment.yml)
- [spo/estimate_offline_values/eval.sh](spo/estimate_offline_values/eval.sh)
- [spo/estimate_offline_values/merge_offline_values.py](spo/estimate_offline_values/merge_offline_values.py)
- [spo/estimate_offline_values/split_dapo_into_subsets.py](spo/estimate_offline_values/split_dapo_into_subsets.py)
- [verl_tinker/README.md](verl_tinker/README.md)
- [verl_tinker/src/verl_tinker/backends/colocated.py](verl_tinker/src/verl_tinker/backends/colocated.py)
- [verl_tinker/src/verl_tinker/tinker_router.py](verl_tinker/src/verl_tinker/tinker_router.py)
- [verl_tinker/tests/test_colocated_backend.py](verl_tinker/tests/test_colocated_backend.py)
- [verl_tinker/tests/test_tinker_router.py](verl_tinker/tests/test_tinker_router.py)

</details>



This glossary defines technical terms, architectural components, and domain-specific jargon used throughout the `verl-recipe` repository. It serves as a reference for engineers to map high-level concepts to specific code entities.

## Core System Entities

### TaskRunner
The top-level orchestrator responsible for defining the resource requirements and initializing the training components. It bridges the gap between Hydra configurations and the distributed Ray environment.
*   **Implementation**: `BaseTaskRunner` provides the foundational logic for adding actor, critic, and reward model workers [dapo/main_dapo.py:38-40]().
*   **Data Flow**: It initializes the `ResourcePoolManager` and passes it to the `Trainer` class [dapo/main_dapo.py:73-111]().

### RayWorkerGroup (WG)
A verl abstraction for a group of Ray actors that share a common role (e.g., Actor, Rollout, or Reference) and are placed within a specific `RayResourcePool`.
*   **Implementation**: Defined in `verl.single_controller.ray.RayWorkerGroup`.
*   **Usage**: Used in `ColocatedBackend` to manage the lifecycle of colocated training and inference workers [verl_tinker/src/verl_tinker/backends/colocated.py:123-124]().

### DataProto
The unified data container used for passing batches between different stages of the RL pipeline (Rollout -> Reward -> Training).
*   **Implementation**: `verl.protocol.DataProto`.
*   **Usage**: Used in trainers to wrap `TensorDict` objects and metadata like `temperature` [dapo/dapo_ray_trainer.py:152-153]().

---

## verl-tinker Subsystem

`verl-tinker` is a compatibility layer that allows Tinker-based clients to use verl's distributed backends.

### ColocatedBackend
A specialized backend where the training Actor (FSDP/VeOmni) and the Rollout engine (vLLM) reside on the same set of GPUs to minimize communication overhead and maximize resource utilization.
*   **Implementation**: `ColocatedBackend` [verl_tinker/src/verl_tinker/backends/colocated.py:91-108]().
*   **Key Function**: `_prepare_model_roles` manages the sleep/wake transitions between training and rollout states [verl_tinker/src/verl_tinker/backends/colocated.py:150]().

### FifoReadWriteGate
A concurrency controller that allows multiple `SAMPLE` operations to run in parallel while treating all other operations (like `optim_step` or `forward_backward`) as exclusive barriers.
*   **Implementation**: `FifoReadWriteGate` [verl_tinker/src/verl_tinker/tinker_router.py:107-132]().
*   **Logic**: Uses an `asyncio.Event` queue to manage FIFO ordering [verl_tinker/src/verl_tinker/tinker_router.py:128]().

### ModelLifecycle
A state machine that tracks whether the Actor, Reference, or Rollout models are currently "awake" (on GPU) or "asleep" (offloaded).
*   **Implementation**: `ModelLifecycle` [verl_tinker/src/verl_tinker/backends/model_lifecycle.py:38]().
*   **Usage**: Initialized during `ColocatedBackend` setup to manage offloading [verl_tinker/src/verl_tinker/backends/colocated.py:143-148]().

### Tinker-to-Code Mapping
The following diagram illustrates how external Tinker API requests are routed to internal code entities within the `verl-tinker` recipe.

**Tinker Request Routing**
```mermaid
graph TD
    subgraph "External API (FastAPI)"
        A["/api/v1/sample"]
        B["/api/v1/forward_backward"]
        C["/api/v1/optim_step"]
    end

    subgraph "TinkerServer (tinker_router.py)"
        D["TinkerServer.sample"]
        E["TinkerServer.forward_backward"]
        F["TinkerServer.optim_step"]
        G["FifoReadWriteGate"]
    end

    subgraph "Backend (ColocatedBackend)"
        H["tinker_ops.sample"]
        I["tinker_ops.forward_backward"]
        J["tinker_ops.optim_step"]
        K["ModelLifecycle (Sleep/Wake)"]
    end

    A --> D
    B --> E
    C --> F
    D --> G
    E --> G
    F --> G
    G --> H
    G --> I
    G --> J
    H & I & J --> K
```
*Sources: [verl_tinker/src/verl_tinker/tinker_router.py:203-214](), [verl_tinker/src/verl_tinker/backends/colocated.py:91-108]()*

---

## Dynamo Rollout Terms

### ThunderAgent
A high-performance program-aware scheduler used in the Dynamo rollout backend to optimize throughput and manage KV-cache routing.
*   **Implementation**: `DynamoThunderAgentReplica` [dynamo/register.py:12]().
*   **Configuration**: Enabled via `actor_rollout_ref.rollout.engine_kwargs.dynamo.thunderagent.enabled` [dynamo/config/dynamo_trainer.yaml:30-31]().

### KV-Aware Router
A routing strategy in Dynamo that sends requests to specific rollout replicas based on the prefix of the prompt to maximize KV-cache hits.
*   **Configuration**: Set via `router_mode: kv` in the Hydra config [dynamo/config/dynamo_trainer.yaml:35]().

---

## Algorithm & Training Terms

### DAPO (Direct Alignment with Preference Optimization)
A training recipe that extends PPO with specific preference-based optimizations and response filtering.
*   **Implementation**: `RayDAPOTrainer` [dapo/dapo_ray_trainer.py:45]().
*   **Key Function**: `compute_kl_related_metrics` calculates entropy and reference log-probabilities [dapo/dapo_ray_trainer.py:50-79]().

### Agent Loop Manager
A component that manages the multi-turn interaction between the LLM and an environment (e.g., a sandbox or a math judge).
*   **Implementation**: `NeMoGymAgentLoopManager` for NeMo Gym integration [nemo_gym/README.rst:142]().
*   **Usage**: Configured in the `actor_rollout_ref.rollout.agent` section of the YAML [dynamo/config/dynamo_trainer.yaml:26-27]().

### Model-Code Association
This diagram maps high-level RL roles to the specific classes and workers implemented in the codebase.

**RL Role to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Role"
        RoleActor["Actor (Learner)"]
        RoleRollout["Rollout (Generator)"]
        RoleRef["Reference Policy"]
    end

    subgraph "Code Entity (verl-recipe)"
        WorkerTinker["TinkerActorRolloutRefWorker"]
        TrainerDAPO["RayDAPOTrainer"]
        ReplicaVLLM["vLLM Rollout Replica"]
    end

    RoleActor --- WorkerTinker
    RoleActor --- TrainerDAPO
    RoleRollout --- ReplicaVLLM
    RoleRef --- WorkerTinker
    
    WorkerTinker -.-> |"implements"| to_actor["to_actor()"]
    WorkerTinker -.-> |"implements"| to_ref["to_ref()"]
    TrainerDAPO -.-> |"calls"| fit["fit()"]
```
*Sources: [verl_tinker/src/verl_tinker/backends/colocated.py:58-68](), [dapo/dapo_ray_trainer.py:45-81]()*

---

## Infrastructure & Configuration

### REQUIRED_VERL.txt
A version pinning file found in every recipe directory. It ensures compatibility between the recipe and a specific version/commit of the core `verl` framework.
*   **Structure**: Contains `VERL_COMMIT`, `RECIPE_SUBMODULE_COMMIT`, and the `pip install` command [README.md:23-27]().
*   **Usage**: Read by `install_verl.sh` to set up the environment [README.md:33-35]().

### External Libs
A configuration mechanism to import custom Python modules (like custom kernels or model registrations) into the Ray workers before they start.
*   **Usage**: Defined in `config.external_libs` and processed by `import_external_libs` [verl_tinker/src/verl_tinker/backends/colocated.py:136-138]().

| Term | Code Pointer | Description |
| :--- | :--- | :--- |
| **MFU** | `old_log_prob_mfu` [dapo/dapo_ray_trainer.py:55]() | Model Flops Utilization; a performance metric for actor inference. |
| **Offload** | `_enable_offload` [verl_tinker/src/verl_tinker/backends/colocated.py:121]() | The process of moving model weights/optimizer states to CPU to save GPU memory. |
| **Ingress** | `@serve.ingress(app)` [verl_tinker/src/verl_tinker/tinker_router.py:202]() | The entry point for FastAPI routes within a Ray Serve deployment. |
| **DataProtoFuture** | `DataProtoFuture` [verl_tinker/src/verl_tinker/backends/colocated.py:37]() | An awaitable object representing a future `DataProto` result from an async operation. |

`Sources: [verl_tinker/src/verl_tinker/tinker_router.py](), [verl_tinker/src/verl_tinker/backends/colocated.py](), [dapo/dapo_ray_trainer.py](), [README.md](), [dynamo/config/dynamo_trainer.yaml]()`