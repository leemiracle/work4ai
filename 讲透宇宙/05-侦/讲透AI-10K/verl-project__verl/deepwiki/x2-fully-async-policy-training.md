<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl · extra page Fully Async Policy Training · fetched 2026-11-19 -->

# Fully Async Policy Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advance/fully_async.md](docs/advance/fully_async.md)
- [docs/perf/best_practices.rst](docs/perf/best_practices.rst)
- [tests/workers/rollout/test_vllm_cli_args_on_cpu.py](tests/workers/rollout/test_vllm_cli_args_on_cpu.py)
- [verl/experimental/fully_async_policy/README.md](verl/experimental/fully_async_policy/README.md)
- [verl/experimental/fully_async_policy/README_zh.md](verl/experimental/fully_async_policy/README_zh.md)
- [verl/experimental/fully_async_policy/shell/dapo_30b_a3b_base_math_fsdp.sh](verl/experimental/fully_async_policy/shell/dapo_30b_a3b_base_math_fsdp.sh)
- [verl/experimental/fully_async_policy/shell/dapo_30b_a3b_math_fsdp_npu.sh](verl/experimental/fully_async_policy/shell/dapo_30b_a3b_math_fsdp_npu.sh)
- [verl/experimental/fully_async_policy/shell/dapo_7b_math_fsdp2_16_16.sh](verl/experimental/fully_async_policy/shell/dapo_7b_math_fsdp2_16_16.sh)
- [verl/experimental/fully_async_policy/shell/dapo_7b_math_fsdp2_32_32.sh](verl/experimental/fully_async_policy/shell/dapo_7b_math_fsdp2_32_32.sh)
- [verl/experimental/fully_async_policy/shell/dapo_7b_math_fsdp2_4_12.sh](verl/experimental/fully_async_policy/shell/dapo_7b_math_fsdp2_4_12.sh)
- [verl/experimental/fully_async_policy/shell/dapo_7b_math_fsdp2_4_4.sh](verl/experimental/fully_async_policy/shell/dapo_7b_math_fsdp2_4_4.sh)
- [verl/experimental/fully_async_policy/shell/dapo_7b_math_fsdp2_64_64.sh](verl/experimental/fully_async_policy/shell/dapo_7b_math_fsdp2_64_64.sh)
- [verl/experimental/fully_async_policy/shell/dapo_7b_math_fsdp2_8_8.sh](verl/experimental/fully_async_policy/shell/dapo_7b_math_fsdp2_8_8.sh)
- [verl/experimental/fully_async_policy/shell/geo3k_qwen3vl_30b_a3b_fsdp2_32_32.sh](verl/experimental/fully_async_policy/shell/geo3k_qwen3vl_30b_a3b_fsdp2_32_32.sh)

</details>



## Purpose and Scope
This document specifies the fully asynchronous PPO training infrastructure within `verl` [docs/advance/fully_async.md:7-8](). It details the architectural decoupling of the Trainer and Rollouter components, the streaming inference dataflow via `MessageQueue`, freshness control (`staleness_threshold`), and `partial_rollout` mechanisms designed to maximize hardware utilization and mitigate long-tail latency [docs/advance/fully_async.md:16-27]().

Sources: [docs/advance/fully_async.md:7-8](), [docs/advance/fully_async.md:16-27]()

---

## Overview and System Architecture

The fully asynchronous PPO policy architecture isolates computing resources between the model update engine (Trainer) and sequence generation engine (Rollouter) [docs/advance/fully_async.md:44-45](). By overlapping generation and training phases, the system eliminates idle states caused by sequence length variance [docs/advance/fully_async.md:79-83]().

### System Entity Mapping

| System Component | Code Entity | File Path |
| :--- | :--- | :--- |
| **Async Trainer** | `PPOTrainerSeparateAsync` | [verl/trainer/ppo/v1/trainer_separate_async.py:45]() |
| **Base Trainer** | `PPOTrainer` | [verl/trainer/ppo/v1/trainer_base.py:113]() |
| **Detached Actor Worker** | `DetachActorWorker` | [verl/trainer/ppo/v1/trainer_separate_async.py:117-126]() |
| **Replay Buffer (Async)** | `ReplayBufferAsync` | [verl/trainer/ppo/v1/replay_buffer.py:153]() |
| **LLM Server Manager (Fully Async)** | `FullyAsyncLLMServerClient`, `LLMServerManager` | [verl/workers/rollout/llm_server.py:33]() |

Sources: [verl/trainer/ppo/v1/trainer_separate_async.py:45](), [verl/trainer/ppo/v1/trainer_base.py:113](), [verl/trainer/ppo/v1/trainer_separate_async.py:117-126](), [verl/trainer/ppo/v1/replay_buffer.py:153](), [verl/workers/rollout/llm_server.py:33]()

### Data Flow and Synchronization Architecture

Title: "Fully Async Policy Dataflow and Code Entity Integration"

```mermaid
graph TD
    subgraph RolloutNodeSpace["RolloutNodeSpace"]
        R["LLMServerManager"]
        RR["RolloutReplica"]
    end

    subgraph TrainingNodeSpace["TrainingNodeSpace"]
        T["PPOTrainerSeparateAsync"]
        TW["DetachActorWorker"]
        CW["CriticWorker"]
    end

    TQ["TransferQueue"]
    CE["CheckpointEngineManager"]

    R -- "Generates samples" --> TQ
    TQ -- "Fetches batches" --> T
    T -- "Trains on batches" --> TW
    T -- "Triggers parameter sync" --> CE
    CE -- "NCCL Broadcast" --> R
    R -- "Updates weights" --> RR
    
    style TQ stroke-dasharray: 5 5
```

Sources: [docs/advance/fully_async.md:65-78](), [verl/trainer/ppo/v1/trainer_separate_async.py:58-63](), [verl/trainer/ppo/v1/trainer_separate_async.py:68-70](), [verl/trainer/ppo/v1/trainer_separate_async.py:115-126]()

---

## Implementation Details

### `PPOTrainerSeparateAsync`
`PPOTrainerSeparateAsync` [verl/trainer/ppo/v1/trainer_separate_async.py:45]() is the core trainer class for the fully asynchronous system. It inherits from `PPOTrainer` [verl/trainer/ppo/v1/trainer_base.py:113]() and manages the decoupled training and rollout processes.

Key aspects of its implementation include:
*   **Resource Isolation**: Unlike hybrid engine setups, `PPOTrainerSeparateAsync` ensures that the Rollouter and Trainer use separate computing resources, which must be explicitly configured [docs/advance/fully_async.md:44-45]().
*   **Parameter Synchronization**: It defines `parameter_sync_step` [verl/trainer/ppo/v1/trainer_base.py:130]() which dictates how many local training updates occur before a parameter synchronization with the Rollouter. This synchronization uses NCCL primitives via `CheckpointEngineManager` [docs/advance/fully_async.md:49-51]().
*   **Hybrid Rollout Switching**: The trainer can dynamically switch between `TRAINER` and `ROLLOUT` modes for its hybrid replicas based on buffer depth and configured thresholds, managed by `_init_hybrid_rollout_state` [verl/trainer/ppo/v1/trainer_separate_async.py:112-113](). This feature is enabled by `HybridRolloutSwitchConfig` [verl/trainer/ppo/v1/trainer_separate_async.py:86]().
*   **DetachActorWorker**: It replaces the standard `ActorRolloutRefWorker` with `DetachActorWorker` [verl/trainer/ppo/v1/trainer_separate_async.py:117-126]() to enable CPU saving/restoring of model states, crucial for decoupled PPO when `parameter_sync_step > 1`.

Sources: [verl/trainer/ppo/v1/trainer_separate_async.py:45-136](), [verl/trainer/ppo/v1/trainer_base.py:113](), [docs/advance/fully_async.md:44-51]()

### Rollouter and LLM Management
The Rollouter component is responsible for generating samples asynchronously. In this fully async setup, it leverages `FullyAsyncLLMServerClient` [verl/workers/rollout/llm_server.py:33]() and `LLMServerManager` [verl/workers/rollout/llm_server.py:33]() to manage LLM inference servers (e.g., vLLM or SGLang).

*   **Streaming Inference**: The Rollouter generates samples one by one, and data transmission uses a single sample as the minimum transmission unit [docs/advance/fully_async.md:51-53]().
*   **Partial Rollout**: During parameter synchronization, the Rollouter can pause ongoing rollouts (`sleep()`) and resume them later (`resume()`), saving partial samples and reducing wait times [docs/advance/fully_async.md:55-59](). This is handled by the LLM server's submission gate, which can be closed to prevent new requests and reopened after sync [tests/workers/rollout/rollout_vllm/test_submitter_gate_on_cpu.py:70-75]().

Sources: [docs/advance/fully_async.md:51-59](), [verl/workers/rollout/llm_server.py:33](), [tests/workers/rollout/rollout_vllm/test_submitter_gate_on_cpu.py:70-75]()

### `ReplayBufferAsync`
The `ReplayBufferAsync` class [verl/trainer/ppo/v1/replay_buffer.py:153]() is specifically designed for asynchronous training. It uses `TransferQueue` as a key-value store to manage trajectories [verl/trainer/ppo/v1/replay_buffer.py:63-66]().

*   **Asynchronous Sample Consumption**: The trainer fetches samples from the `TransferQueue` as they become available, allowing for continuous training while new samples are being generated [docs/advance/fully_async.md:70-71]().
*   **Freshness Control**: `ReplayBufferAsync` implements mechanisms to control the staleness of samples, ensuring that the trainer primarily uses data generated by recent policy versions. This is governed by `max_off_policy_threshold` and `max_off_policy_strategy` [verl/trainer/ppo/v1/replay_buffer.py:118-123]().
*   **DAPO Filtering**: It supports filtering groups based on reward metrics to handle cases where all trajectories in a group have identical rewards, which is relevant for async reward computation [verl/trainer/ppo/v1/replay_buffer.py:98-99]().

Sources: [verl/trainer/ppo/v1/replay_buffer.py:63-130](), [docs/advance/fully_async.md:70-71]()

---

## Key Classes and Functions

### `PPOTrainerSeparateAsync`
This class [verl/trainer/ppo/v1/trainer_separate_async.py:45]() orchestrates the fully asynchronous PPO training loop. It manages the interaction between the decoupled trainer and rollout components, including parameter synchronization and hybrid engine switching.

Sources: [verl/trainer/ppo/v1/trainer_separate_async.py:45]()

### `DetachActorWorker`
This worker class is used for the actor and reference policies in the `PPOTrainerSeparateAsync` setup. It provides the capability to save and restore its state to/from CPU, which is essential for enabling partial rollout and efficient parameter synchronization without blocking GPU resources [verl/trainer/ppo/v1/trainer_separate_async.py:117-126]().

Sources: [verl/trainer/ppo/v1/trainer_separate_async.py:117-126]()

### `ReplayBufferAsync`
As described above, this class [verl/trainer/ppo/v1/replay_buffer.py:153]() handles the asynchronous ingestion and sampling of trajectories from the `TransferQueue`, incorporating staleness control and filtering mechanisms.

Sources: [verl/trainer/ppo/v1/replay_buffer.py:153]()

### `FullyAsyncLLMServerClient` and `LLMServerManager`
These classes [verl/workers/rollout/llm_server.py:33]() are responsible for managing the LLM inference servers that perform the rollout. `FullyAsyncLLMServerClient` provides an asynchronous interface for interacting with these servers, while `LLMServerManager` handles their lifecycle, load balancing, and weight updates.

Sources: [verl/workers/rollout/llm_server.py:33]()

---

## Configuration Guidelines

The fully async training workflow relies on parameters under `async_training` [docs/advance/fully_async.md:92-106]():

| Parameter | Description |
| :--- | :--- |
| `trainer.nnodes` | Number of nodes allocated for the Trainer [docs/advance/fully_async.md:93](). |
| `trainer.n_gpus_per_node` | Number of GPUs per node for the Trainer [docs/advance/fully_async.md:94](). |
| `rollout.nnodes` | Number of nodes allocated for the Rollouter [docs/advance/fully_async.md:95](). |
| `rollout.n_gpus_per_node` | Number of GPUs per node for the Rollouter [docs/advance/fully_async.md:96](). |
| `data.train_batch_size` | Not effective in fully async strategy (default 0) [docs/advance/fully_async.md:97](). |
| `data.gen_batch_size` | Uses streaming sample production logic (default 1) [docs/advance/fully_async.md:98](). |
| `rollout.total_rollout_steps` | Total number of rollout samples to generate [docs/advance/fully_async.md:99](). |
| `rollout.test_freq` | How many times Rollouter updates parameters before performing validation [docs/advance/fully_async.md:100](). |
| `actor_rollout_ref.actor.ppo_mini_batch_size` | Global mini-batch size across all workers/GPUs for PPO [docs/advance/fully_async.md:101](). |
| `async_training.trigger_parameter_sync_step` | Number of local trainer updates before a parameter synchronization with the Rollouter [docs/advance/fully_async.md:81-82](). |
| `async_training.staleness_threshold` | Maximum permissible ratio of out-of-date samples, controlling freshness [docs/advance/fully_async.md:83-84](). |
| `async_training.partial_rollout` | Enables saving and resumption of ongoing rollouts during weight updates [docs/advance/fully_async.md:84](). |

Sources: [docs/advance/fully_async.md:92-106](), [docs/advance/fully_async.md:81-84]()

### Shell Launch Scripts

The `verl/experimental/fully_async_policy/shell/` directory contains example shell scripts for launching fully asynchronous training jobs. These scripts demonstrate how to configure various parameters across models and hardware backends.

For instance, `dapo_30b_a3b_math_fsdp_npu.sh` [verl/experimental/fully_async_policy/shell/dapo_30b_a3b_math_fsdp_npu.sh:1-167]() and `geo3k_qwen3vl_30b_a3b_fsdp2_32_32.sh` [verl/experimental/fully_async_policy/shell/geo3k_qwen3vl_30b_a3b_fsdp2_32_32.sh:1-166]() illustrate setups for training models with FSDP/FSDP2 on different accelerators using `rollout_mode="async"` [verl/experimental/fully_async_policy/shell/dapo_30b_a3b_math_fsdp_npu.sh:10]().

Key parameters set in these scripts include:
*   `n_gpus_rollout` and `n_gpus_training`: Define the number of GPUs dedicated to the Rollouter and Trainer respectively [verl/experimental/fully_async_policy/shell/dapo_30b_a3b_math_fsdp_npu.sh:18-19]().
*   `n_nodes_rollout` and `n_nodes_train`: Specify the number of nodes for each component [verl/experimental/fully_async_policy/shell/dapo_30b_a3b_math_fsdp_npu.sh:20-21]().
*   `total_rollout_steps`: The total number of samples to be generated by the Rollouter [verl/experimental/fully_async_policy/shell/dapo_30b_a3b_math_fsdp_npu.sh:50]().
*   `staleness_threshold`: Controls the freshness of samples used for training [verl/experimental/fully_async_policy/shell/dapo_30b_a3b_math_fsdp_npu.sh:53]().
*   `trigger_parameter_sync_step`: Determines how often parameters are synchronized between Trainer and Rollouter [verl/experimental/fully_async_policy/shell/dapo_30b_a3b_math_fsdp_npu.sh:54]().
*   `partial_rollout`: Enables or disables the partial rollout feature [verl/experimental/fully_async_policy/shell/dapo_30b_a3b_math_fsdp_npu.sh:55]().

These scripts typically invoke `verl.experimental.fully_async_policy.fully_async_main` [verl/experimental/fully_async_policy/shell/dapo_30b_a3b_math_fsdp_npu.sh:73]() with configuration entries like `fully_async_ppo_trainer.yaml` and command-line overrides for data, algorithm, model, and trainer parameters.

Sources: [verl/experimental/fully_async_policy/shell/dapo_30b_a3b_math_fsdp_npu.sh:1-167](), [verl/experimental/fully_async_policy/shell/geo3k_qwen3vl_30b_a3b_fsdp2_32_32.sh:1-166](), [verl/experimental/fully_async_policy/shell/dapo_30b_a3b_base_math_fsdp.sh:1-170](), [verl/experimental/fully_async_policy/shell/dapo_7b_math_fsdp2_4_12.sh:1-164](), [verl/experimental/fully_async_policy/shell/dapo_7b_math_fsdp2_16_16.sh:1-161](), [verl/experimental/fully_async_policy/shell/dapo_7b_math_fsdp2_64_64.sh:1-161](), [verl/experimental/fully_async_policy/shell/dapo_7b_math_fsdp2_4_4.sh:1-163](), [verl/experimental/fully_async_policy/shell/dapo_7b_math_fsdp2_8_8.sh:1-161]()

---

