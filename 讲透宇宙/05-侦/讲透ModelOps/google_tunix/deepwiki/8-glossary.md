<!-- source: DeepWiki mcp.deepwiki.com · repo google/tunix · page 8 Glossary · fetched 2026-11-28 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/agentic_rl.md](docs/agentic_rl.md)
- [docs/algorithms.md](docs/algorithms.md)
- [docs/api/api_distillation.rst](docs/api/api_distillation.rst)
- [docs/api/api_generation.rst](docs/api/api_generation.rst)
- [docs/api/api_rl.rst](docs/api/api_rl.rst)
- [docs/api/api_sft.rst](docs/api/api_sft.rst)
- [docs/code-of-conduct.md](docs/code-of-conduct.md)
- [docs/design.md](docs/design.md)
- [docs/intro.md](docs/intro.md)
- [docs/models.md](docs/models.md)
- [docs/performance.md](docs/performance.md)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/rollout.md](docs/rollout.md)
- [scripts/setup_notebook_tpu_single_host.sh](scripts/setup_notebook_tpu_single_host.sh)
- [tests/experimental/orchestrator/batch_assembly_test.py](tests/experimental/orchestrator/batch_assembly_test.py)
- [tests/experimental/orchestrator/orchestrator_test.py](tests/experimental/orchestrator/orchestrator_test.py)
- [tests/experimental/orchestrator/rl_program_test.py](tests/experimental/orchestrator/rl_program_test.py)
- [tests/experimental/rollout/router_replay_end_to_end_test.py](tests/experimental/rollout/router_replay_end_to_end_test.py)
- [tests/rl/grpo/grpo_learner_test.py](tests/rl/grpo/grpo_learner_test.py)
- [tests/rl/ppo/ppo_helpers_test.py](tests/rl/ppo/ppo_helpers_test.py)
- [tests/rl/ppo/ppo_learner_test.py](tests/rl/ppo/ppo_learner_test.py)
- [tests/rl/rl_cluster_test.py](tests/rl/rl_cluster_test.py)
- [tests/rl/rl_learner_test.py](tests/rl/rl_learner_test.py)
- [tests/rl/rl_utils_test.py](tests/rl/rl_utils_test.py)
- [tunix/experimental/docs/orchestrator_plan_v2.md](tunix/experimental/docs/orchestrator_plan_v2.md)
- [tunix/experimental/examples/math_gsm8k_dist/run_gsm8k_dist_grpo.py](tunix/experimental/examples/math_gsm8k_dist/run_gsm8k_dist_grpo.py)
- [tunix/experimental/orchestrator/batch_assembly.py](tunix/experimental/orchestrator/batch_assembly.py)
- [tunix/experimental/orchestrator/orchestrator.py](tunix/experimental/orchestrator/orchestrator.py)
- [tunix/experimental/orchestrator/rl_program.py](tunix/experimental/orchestrator/rl_program.py)
- [tunix/experimental/orchestrator/simple_orchestrator_nb.py](tunix/experimental/orchestrator/simple_orchestrator_nb.py)
- [tunix/models/gemma/model.py](tunix/models/gemma/model.py)
- [tunix/models/gemma3/model.py](tunix/models/gemma3/model.py)
- [tunix/models/llama3/model.py](tunix/models/llama3/model.py)
- [tunix/models/qwen2/model.py](tunix/models/qwen2/model.py)
- [tunix/models/qwen3/model.py](tunix/models/qwen3/model.py)
- [tunix/rl/grpo/grpo_learner.py](tunix/rl/grpo/grpo_learner.py)
- [tunix/rl/ppo/ppo_learner.py](tunix/rl/ppo/ppo_learner.py)
- [tunix/rl/rl_cluster.py](tunix/rl/rl_cluster.py)
- [tunix/rl/rl_learner.py](tunix/rl/rl_learner.py)
- [tunix/rl/utils.py](tunix/rl/utils.py)

</details>



## Purpose and Scope
This page defines codebase-specific terms, abbreviations, domain jargon, and key architectural concepts used across the Tunix library. It serves as a centralized reference for developers navigating the codebase, linking natural language descriptions directly to their corresponding implementations, classes, and modules.

---

## 1. Reinforcement Learning & Algorithm Terminology

- **GRPO (Group Relative Policy Optimization)**: A reinforcement learning algorithm that removes the need for a separate critic/value network by generating multiple response completions per prompt and normalizing rewards within the group to compute relative advantages. Implemented by `GRPOLearner` in `[tunix/rl/grpo/grpo_learner.py:133-143]()`.
- **PPO (Proximal Policy Optimization)**: An actor-critic reinforcement learning method utilizing clipped surrogate objectives and value function fitting. Managed via actor-critic architectures in `[tunix/rl/ppo/ppo_learner.py:1]()`.
- **DAPO (Direct Alignment via Preference Optimization)**: An optimization paradigm aligning LLM outputs directly against preference data without explicit reward modeling [README.md:54-55]().
- **TIS (Truncated Importance Sampling)**: A correction mechanism used when rollout-side log probabilities diverge from trainer-side log probabilities, bounding per-token correction weights to stabilize off-policy updates. Configured via `sampler_is` and `sampler_is_threshold` in `[tunix/rl/grpo/grpo_learner.py:80-84]().`
- **Staleness (`max_staleness`)**: The maximum allowed version lag between the current active policy on the trainer and the policy version used by rollout workers to generate historical trajectories. Managed in `[tunix/experimental/orchestrator/rl_program.py:109-173]()` and `[tunix/experimental/examples/math_gsm8k_dist/run_gsm8k_dist_grpo.py:129-138]()`.

Sources: `[tunix/rl/grpo/grpo_learner.py:47-143]()`, `[tunix/experimental/orchestrator/rl_program.py:108-173]()`, `[README.md:48-57]()`

---

## 2. Distributed Parallelism & Sharding

- **FSDP (Fully Sharded Data Parallel)**: A distributed training strategy where model parameters, gradients, and optimizer states are sharded across a device mesh, gathering them on-the-fly during forward and backward passes. Defined in sharding configurations such as `[tunix/models/qwen3/model.py:137-160]()`.
- **TP (Tensor Parallelism)**: Sharding individual weight tensors and matrix multiplications across multiple devices (e.g., along head or hidden dimensions). Configured in `[tunix/models/qwen3/model.py:141-158]()` and `[tunix/models/gemma3/model.py:71-90]()`.
- **SP (Sequence Parallelism)**: Sharding activation tensors along the sequence length dimension across a device mesh axis to reduce memory overhead during attention and feed-forward operations. Implemented in `[tunix/models/qwen3/model.py:137-140]()`.
- **Pathways**: Google's distributed framework integration enabling multi-host scaling across thousands of TPU/GPU devices for seamless orchestration [README.md:82-83]().

Sources: `[tunix/models/qwen3/model.py:117-160]()`, `[README.md:81-84]()`

---

## 3. Transformer Architecture & Layers

- **RoPE (Rotary Position Embedding)**: Position embedding scheme that rotates query and key vectors in complex planes based on their absolute positions. Configured via `rope_theta` parameters in `[tunix/models/qwen3/model.py:173]()` and `[tunix/models/llama3/model.py:96]()`.
- **GQA (Grouped-Query Attention)**: An attention mechanism variant where multiple query heads share a smaller number of key-value heads to reduce KV cache memory consumption. Controlled by `num_kv_heads` in `[tunix/models/qwen3/model.py:172]()` and `[tunix/models/llama3/model.py:95]()`.
- **Sequence Packing**: A technique that packs multiple variable-length sequences into a single fixed-length token tensor to maximize hardware utilization and prevent padding waste. Implemented via `BatchAssembler` subclasses in `[tunix/experimental/orchestrator/batch_assembly.py:1-100]()` and invoked in `[tunix/experimental/examples/math_gsm8k_dist/run_gsm8k_dist_grpo.py:79-87]()`.

Sources: `[tunix/models/qwen3/model.py:162-174]()`, `[tunix/experimental/orchestrator/batch_assembly.py:1-100]()`

---

## 4. Infrastructure, Checkpointing, & Weight Synchronization

- **Rollout Engine (`RLEngine` / `AbstractRLEngine`)**: The core abstraction managing distributed actor, critic, reference, reward, and rollout models, coordinating weight sharing, memory layout, and trajectory generation. Defined in `[tunix/rl/rl_cluster.py:73-86]()` and extended in experimental orchestrators via `[tunix/experimental/orchestrator/rl_engine_interface.py:1-50]()`.
- **Raiden**: The weight synchronization subsystem responsible for pushing updated trainer weights to remote rollout workers during asynchronous training loops. Configured via `WeightSyncMode` in `[tunix/experimental/examples/math_gsm8k_dist/run_gsm8k_dist_grpo.py:140-148]()`.
- **Orbax (`ocp`)**: JAX's standard checkpointing and artifact management library used for robust saving and restoring of model weights and optimizer states across distributed meshes. Utilized in `[tests/rl/grpo/grpo_learner_test.py:33]()`.
- **MLPerf RCP**: Standard benchmarking metrics and logging utilities used for tracking training throughput and compliance.

Sources: `[tunix/rl/rl_cluster.py:73-158]()`, `[tests/rl/grpo/grpo_learner_test.py:30-35]()`

---

## Architecture-to-Code Mapping Diagrams

### Diagram 1: RL Training & Rollout System Entities
This diagram bridges natural language concepts (Actors, Rollout Engines, Learners) to their concrete codebase entities and files.

```mermaid
graph TD
    A["UserConcepts"] --> B["RLEngine"]
    A --> C["GRPOLearner"]
    A --> D["StandardRLProgram"]

    B --> E["tunix/rl/rl_cluster.py:73"]
    C --> F["tunix/rl/grpo/grpo_learner.py:133"]
    D --> G["tunix/experimental/orchestrator/rl_program.py:88"]

    subgraph "Code Entity Space"
        E
        F
        G
    end
```

Sources: `[tunix/rl/rl_cluster.py:73-86]`, `[tunix/rl/grpo/grpo_learner.py:133-143]`, `[tunix/experimental/orchestrator/rl_program.py:88-96]`

### Diagram 2: Weight Synchronization, Checkpointing, and Sharding Subsystems
This diagram connects domain concepts (Sharding, Weight Sync, Checkpointing) to their underlying modules and classes.

```mermaid
graph TD
    H["DomainConcepts"] --> I["ShardingConfig"]
    H --> J["RaidenSynchronizer"]
    H --> K["OrbaxCheckpointer"]

    I --> L["tunix/models/qwen3/model.py:118"]
    J --> M["tunix/experimental/weight_sync/weight_sync.py:1"]
    K --> N["tests/rl/grpo/grpo_learner_test.py:33"]

    subgraph "Code Entity Space"
        L
        M
        N
    end
```

Sources: `[tunix/models/qwen3/model.py:117-135]`, `[tests/rl/grpo/grpo_learner_test.py:30-35]`