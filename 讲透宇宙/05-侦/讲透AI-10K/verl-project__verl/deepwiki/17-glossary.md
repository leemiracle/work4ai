<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl · page 17 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/sanity.yml](.github/workflows/sanity.yml)
- [docs/examples/config.rst](docs/examples/config.rst)
- [examples/prefix_grouper/README.md](examples/prefix_grouper/README.md)
- [tests/models/test_engine.py](tests/models/test_engine.py)
- [tests/special_e2e/run_ppo_trainer_megatron.sh](tests/special_e2e/run_ppo_trainer_megatron.sh)
- [tests/special_sanity/validate_structure.py](tests/special_sanity/validate_structure.py)
- [tests/test_protocol_on_cpu.py](tests/test_protocol_on_cpu.py)
- [tests/utils/test_prepare_micro_batches_with_group_size.py](tests/utils/test_prepare_micro_batches_with_group_size.py)
- [tests/utils/test_seqlen_balancing.py](tests/utils/test_seqlen_balancing.py)
- [verl/protocol.py](verl/protocol.py)
- [verl/trainer/config/engine/megatron.yaml](verl/trainer/config/engine/megatron.yaml)
- [verl/trainer/config/ppo_megatron_trainer.yaml](verl/trainer/config/ppo_megatron_trainer.yaml)
- [verl/trainer/config/ppo_trainer.yaml](verl/trainer/config/ppo_trainer.yaml)
- [verl/trainer/main_ppo.py](verl/trainer/main_ppo.py)
- [verl/trainer/ppo/core_algos.py](verl/trainer/ppo/core_algos.py)
- [verl/trainer/ppo/prefix_grouper_utils.py](verl/trainer/ppo/prefix_grouper_utils.py)
- [verl/trainer/ppo/ray_trainer.py](verl/trainer/ppo/ray_trainer.py)
- [verl/utils/seqlen_balancing.py](verl/utils/seqlen_balancing.py)
- [verl/workers/engine/base.py](verl/workers/engine/base.py)
- [verl/workers/engine/fsdp/transformer_impl.py](verl/workers/engine/fsdp/transformer_impl.py)
- [verl/workers/engine/megatron/transformer_impl.py](verl/workers/engine/megatron/transformer_impl.py)
- [verl/workers/engine_workers.py](verl/workers/engine_workers.py)
- [verl/workers/engine_workers_tinker.py](verl/workers/engine_workers_tinker.py)
- [verl/workers/rollout/replica.py](verl/workers/rollout/replica.py)
- [verl/workers/rollout/sglang_rollout/async_sglang_server.py](verl/workers/rollout/sglang_rollout/async_sglang_server.py)
- [verl/workers/rollout/sglang_rollout/sglang_rollout.py](verl/workers/rollout/sglang_rollout/sglang_rollout.py)
- [verl/workers/rollout/trtllm_rollout/trtllm_async_server.py](verl/workers/rollout/trtllm_rollout/trtllm_async_server.py)
- [verl/workers/rollout/vllm_rollout/vllm_async_server.py](verl/workers/rollout/vllm_rollout/vllm_async_server.py)

</details>



## Purpose and Scope
This page provides definitions, technical details, code pointers, and architectural mappings for codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the **verl** framework to assist onboarding engineers and developers navigating the repository.

Sources: [verl/trainer/ppo/ray_trainer.py:17-41]()

---

## Architectural Concepts

### HybridFlow
The core programming model of verl that combines a single-controller paradigm (for high-level orchestration, dataflow management, and global state tracking) with a multi-controller paradigm (for low-level distributed model execution across worker nodes) [verl/trainer/ppo/ray_trainer.py:17-19](). It enables users to express complex reinforcement learning workflows, such as PPO or GRPO, in a compact, procedural style while delegating heavy tensor computation to sharded backends. The `RayPPOTrainer` serves as the primary single controller [verl/trainer/ppo/ray_trainer.py:17-19]().

### 3D-HybridEngine
A specialized execution engine designed to eliminate memory redundancy and minimize communication overhead when transitioning models between training phases (e.g., FSDP or Megatron parameter sharding) and generation/rollout phases (e.g., vLLM or SGLang inference servers) [verl/workers/engine/fsdp/transformer_impl.py:115-120](), [verl/workers/engine/megatron/transformer_impl.py:23-26]().

### ResourcePool
An abstraction managed by `ResourcePoolManager` that handles GPU cluster allocation, slot mapping, and topology placement for different RL components (such as Actors, Critics, and Rollout workers) [verl/trainer/ppo/ray_trainer.py:37-38](). It ensures that model replicas are properly bound to designated sets of physical accelerators across the distributed cluster.

Sources: [verl/trainer/ppo/ray_trainer.py:17-38](), [verl/workers/engine/fsdp/transformer_impl.py:115-120](), [verl/workers/engine/megatron/transformer_impl.py:23-26]()

---

## Data Structures

### DataProto
The fundamental data exchange container in verl, built on top of `TensorDict`. It standardizes how batched multi-modal inputs, prompts, responses, attention masks, token-level rewards, and log-probabilities are transmitted between distributed workers and trainers [verl/trainer/ppo/ray_trainer.py:35-36](). It includes utility wrappers like `pad_dataproto_to_divisor` and `unpad_dataproto` to handle variable sequence lengths and distributed sharding constraints [verl/trainer/ppo/ray_trainer.py:36-37]().

### TensorDict
A high-performance dictionary-like container from the `tensordict` library that manages collections of tensors sharing common leading batch dimensions. Verl uses utility modules (`verl.utils.tensordict_utils`) to slice, reshape, and manipulate these batches during advantage calculation and loss optimization [verl/workers/engine/megatron/transformer_impl.py:27-31]().

Sources: [verl/trainer/ppo/ray_trainer.py:35-37](), [verl/workers/engine/megatron/transformer_impl.py:27-31]()

---

## Worker Roles

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Actor** | The primary policy neural network undergoing training, responsible for policy updates and computing policy losses. | [verl/trainer/config/ppo_trainer.yaml:13-14]() |
| **Rollout** | The inference instance (backed by vLLM or SGLang) used to sample completion sequences from the policy model. | [verl/trainer/config/ppo_trainer.yaml:23-24]() |
| **Reference** | A frozen snapshot of the initial policy model used to compute KL divergence penalties, preventing excessive policy drift. | [verl/trainer/config/ppo_trainer.yaml:19-21]() |
| **Critic** | The value function model trained alongside the Actor to estimate state returns and reduce variance in policy gradients. | [verl/trainer/config/ppo_trainer.yaml:30-31]() |
| **Teacher** | An auxiliary model used in distillation pipelines to generate token-level guidance and log-probabilities for student training. | [verl/trainer/main_ppo.py:145-145]() |

Sources: [verl/trainer/config/ppo_trainer.yaml:13-31](), [verl/trainer/main_ppo.py:145-145]()

---

## Training Jargon

### Advantage Estimation
The algorithmic process of computing relative performance metrics for actions taken by the policy. Verl provides an extensible `AdvantageEstimator` registry [verl/trainer/ppo/core_algos.py:88-111]() supporting:
*   **GAE**: Generalized Advantage Estimation [verl/trainer/config/ppo_trainer.yaml:77-78]()
*   **GRPO**: Group Relative Policy Optimization, bypassing the Critic by normalizing rewards within generated groups [verl/trainer/ppo/core_algos.py:98-98]()
*   **RLOO**: REINFORCE Leave-One-Out [verl/trainer/ppo/core_algos.py:102-102]()
*   **GDPO**: Generalized Preference Optimization [verl/trainer/ppo/core_algos.py:110-110]()

### KL Penalty
A regularization mechanism added to token-level rewards to constrain the distance between the current policy and the reference policy [verl/trainer/config/ppo_trainer.yaml:101-105](). Implemented dynamically via fixed or adaptive controllers within `apply_kl_penalty` [verl/trainer/ppo/ray_trainer.py:78-78]().

### Sequence Packing (Remove Padding)
A throughput optimization where padding tokens are stripped from batches and sequences are concatenated into 1D arrays, avoiding wasted compute cycles during distributed training. Controlled via `use_remove_padding` [docs/examples/config.rst:153-153]().

### Weight Synchronization
The distributed communication phase where updated weights from the training engine are synchronized into inference engines (`vLLM` or `SGLang`) via inter-process communication or dedicated adapters [verl/workers/rollout/vllm_rollout/vllm_async_server.py:103-115](), [verl/workers/rollout/sglang_rollout/sglang_rollout.py:128-134]().

Sources: [verl/trainer/ppo/ray_trainer.py:78-78](), [verl/trainer/config/ppo_trainer.yaml:77-105](), [verl/trainer/ppo/core_algos.py:88-111](), [docs/examples/config.rst:153-153](), [verl/workers/rollout/vllm_rollout/vllm_async_server.py:103-115](), [verl/workers/rollout/sglang_rollout/sglang_rollout.py:128-134]()

---

## Technical Diagrams

### Natural Language Space to Code Entity Space: Worker Orchestration
This diagram bridges high-level reinforcement learning abstractions to the specific implementation classes and distributed servers inside the codebase.

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["ActorPolicy"]
        B["RolloutEngine"]
        C["ValueFunction"]
    end

    subgraph CodeEntitySpace
        D["TrainingWorker"]
        E["vLLMHttpServer"]
        F["SGLangHttpServer"]
        H["TrainingWorker"]
        I["MegatronEngine"]
        J["FSDPEngine"]
        K["AsyncLLM"]
        L["ServerAdapter"]

        A --> D
        B --> E
        B --> F
        C --> H

        D -->|"uses"| I
        D -->|"or"| J
        E -->|"wraps"| K
        F -->|"inherits"| L
    end
```
Sources: [verl/trainer/ppo/ray_trainer.py:38-39](), [verl/workers/rollout/vllm_rollout/vllm_async_server.py:103-115](), [verl/workers/rollout/sglang_rollout/sglang_rollout.py:128-134](), [verl/workers/engine_workers.py:112-112]()

### Data Flow: DataProto Lifecycle
This diagram illustrates the step-by-step transformation of `DataProto` objects through generation, reward adjustment, advantage calculation, and policy updating.

```mermaid
graph LR
    subgraph DataGeneration
        P["Dataset"] --> R["BaseRollout.generate_sequences()"]
        R --> DP1["DataProto_Responses"]
    end

    subgraph Processing
        DP1 --> Rew["apply_kl_penalty()"]
        Rew --> DP2["DataProto_Rewards"]
        DP2 --> Adv["get_adv_estimator_fn()"]
        Adv --> DP3["DataProto_Advantages"]
    end

    subgraph Optimization
        DP3 --> Train["RayPPOTrainer"]
    end

    direction LR
```
Sources: [verl/trainer/ppo/ray_trainer.py:78-117](), [verl/trainer/ppo/core_algos.py:137-150](), [verl/workers/rollout/base.py:1-1]()

---

## Infrastructure Terms

### Checkpoint Manager
The subsystem handling model state serialization, restoration, and sharded state dict management via backends like `MegatronCheckpointManager` and `FSDPCheckpointManager` [verl/workers/engine/megatron/transformer_impl.py:32-32](), [verl/workers/engine/fsdp/transformer_impl.py:38-38]().

### Ulysses Sequence Parallel
A communication-efficient sequence parallelism approach that partitions tensor sequence dimensions across designated process groups [verl/workers/engine/fsdp/transformer_impl.py:159-163]().

### Router Replay
A mechanism for Mixture-of-Experts (MoE) models that records expert routing decisions during inference rollout and replays them during training updates to guarantee consistency [verl/workers/engine/megatron/transformer_impl.py:46-46](). Routes are attached to micro-batches via `_attach_dcp_recorded_routes` [verl/workers/engine/megatron/transformer_impl.py:140-153]().

### Multi-Token Prediction (MTP)
An optimization allowing models to predict multiple subsequent tokens concurrently, leveraging specialized loss helpers in Megatron integration paths [verl/workers/engine/megatron/transformer_impl.py:66-68]().

### Rollout Correction
Techniques addressing distribution mismatch between old rollout policies and updated training policies via importance sampling weights and rejection thresholds [verl/trainer/config/ppo_trainer.yaml:39-40]().

### Agent Loop
An orchestration framework supporting multi-turn rollouts, environment interactions, and agentic workflows via `AgentLoopManager` and `LLMServerManager` [verl/trainer/main_ppo.py:127-147](), [verl/trainer/ppo/ray_trainer.py:74-74]().

### SkipManager
A debugging framework utility used to bypass specific training loop phases during experimentation [verl/trainer/ppo/ray_trainer.py:70-70]().

### TransferQueue
An experimental queue-based mechanism enabling decoupled, asynchronous data streaming between standalone rollout producers and training consumers [verl/trainer/config/ppo_trainer.yaml:45-46](), [verl/trainer/main_ppo.py:75-78]().

Sources:
* [verl/workers/engine/megatron/transformer_impl.py:32-68](), [verl/workers/engine/megatron/transformer_impl.py:140-153]()
* [verl/workers/engine/fsdp/transformer_impl.py:38-38](), [verl/workers/engine/fsdp/transformer_impl.py:159-163]()
* [verl/trainer/config/ppo_trainer.yaml:39-46]()
* [verl/trainer/main_ppo.py:75-78](), [verl/trainer/main_ppo.py:127-147]()
* [verl/trainer/ppo/ray_trainer.py:70-74]()