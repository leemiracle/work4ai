<!-- source: DeepWiki mcp.deepwiki.com · repo google/tunix · extra page RLLearner Base and Training Orchestration · fetched 2026-11-28 -->

# RLLearner Base and Training Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/qlora_llama3_gpu.ipynb](examples/qlora_llama3_gpu.ipynb)
- [tests/rl/grpo/grpo_learner_test.py](tests/rl/grpo/grpo_learner_test.py)
- [tests/rl/ppo/ppo_helpers_test.py](tests/rl/ppo/ppo_helpers_test.py)
- [tests/rl/ppo/ppo_learner_test.py](tests/rl/ppo/ppo_learner_test.py)
- [tests/rl/rl_cluster_test.py](tests/rl/rl_cluster_test.py)
- [tests/rl/rl_learner_test.py](tests/rl/rl_learner_test.py)
- [tests/rl/rl_utils_test.py](tests/rl/rl_utils_test.py)
- [tunix/rl/grpo/grpo_learner.py](tunix/rl/grpo/grpo_learner.py)
- [tunix/rl/ppo/ppo_learner.py](tunix/rl/ppo/ppo_learner.py)
- [tunix/rl/queue/data_queue.py](tunix/rl/queue/data_queue.py)
- [tunix/rl/rl_cluster.py](tunix/rl/rl_cluster.py)
- [tunix/rl/rl_learner.py](tunix/rl/rl_learner.py)
- [tunix/rl/utils.py](tunix/rl/utils.py)
- [tunix/sft/hooks.py](tunix/sft/hooks.py)

</details>



## Purpose and Scope

This document details the reinforcement learning (RL) training orchestration stack in Tunix, centered around the `RLLearner` abstract base class located in `tunix/rl/rl_learner.py`. It covers abstract interface requirements, data preparation pipelines, queue management, micro-batching, sequence packing token budgets, and how concrete algorithm implementations like `GRPOLearner` and `PPOLearner` drive the actor-critic training loop interacting with `RLEngine`.

For rollout and inference worker details, see page 4.2.5. For GRPO/PPO algorithm specifics, see page 4.2.2.

---

## The `RLLearner` Abstract Base Class

The `RLLearner` abstract base class [tunix/rl/rl_learner.py:54-56]() defines the standardized framework for all RL training algorithms in Tunix. It manages state synchronization, reward manager setup, metric logging hooks, training and evaluation iteration counters, and validation of token budgets against hardware constraints.

### Class Architecture and Code Mapping

```mermaid
classDiagram
    class RLLearner["RLLearner<br/>(tunix/rl/rl_learner.py)"] {
        +rl_engine: RLEngine
        +algo_config: TConfig
        +reward_manager: BaseRewardManager
        +metric_fns: Sequence[MetricFn]
        +_generate_and_compute_advantage(training_input, mode) TrainExample
        +_compute_trajectory_ids(example, steps) List[str]
        +_num_iterations() int
        +_num_generations() int
    }
    
    class GRPOLearner["GRPOLearner<br/>(tunix/rl/grpo/grpo_learner.py)"] {
        +algo_config: GRPOConfig
        +_generate_and_compute_advantage() TrainExample
    }
    
    class PPOLearner["PPOLearner<br/>(tunix/rl/ppo/ppo_learner.py)"] {
        +algo_config: PPOConfig
        +_generate_and_compute_advantage() TrainExample
    }
    
    RLLearner <|-- GRPOLearner
    RLLearner <|-- PPOLearner
```
**Sources:** [tunix/rl/rl_learner.py:54-180](), [tunix/rl/grpo/grpo_learner.py:133-145](), [tunix/rl/ppo/ppo_learner.py:118-132]()

Key responsibilities initialized in `RLLearner.__init__` [tunix/rl/rl_learner.py:58-163]():
- **Reward Manager Resolution**: Looks up and instantiates reward manager functions via the function registry [tunix/rl/rl_learner.py:88-94]().
- **Trainer External Management**: Marks `rl_engine.actor_trainer` and `critic_trainer` as externally managed (`is_managed_externally = True`) to let the learner orchestrate step execution [tunix/rl/rl_learner.py:97-100]().
- **Packing Budget Validation**: Validates `max_seq_token_per_tpu` against maximum prompt and response lengths to prevent sequence overflow during training [tunix/rl/rl_learner.py:109-128]().
- **Weight Synchronization Checks**: Determines whether weight synchronization (`should_sync_weights`) is necessary based on model backbone and weight sharing between actor and rollout modules [tunix/rl/rl_learner.py:137-142]().

---

## Data Preparation and Queue Management

Data flow into `RLLearner` involves iterator processing, shuffling seeds, batch repetition, and data queues. During training orchestration, data is fetched from datasets using asynchronous or synchronous queue mechanisms.

### Data Queue and Iteration Pipeline

```mermaid
graph TB
    subgraph DataPipeline["Data Pipeline & Queue (tests/rl/grpo/grpo_learner_test.py)"]
        Dataset["Dataset / Grain Iterator"] -->|"iterator.next()"| PrepareData["_prepare_data()"]
        PrepareData -->|"Shuffle & Repeat"| Queue["SimpleDataQueue<br/>(queue_lib.SimpleDataQueue)"]
        Queue -->|"get(block=True)"| Batch["Training Batch"]
    end
    
    subgraph Learner["RLLearner Orchestration"]
        Batch --> GenAdv["_generate_and_compute_advantage()"]
        GenAdv --> Optimizer["Actor / Critic Update Loop"]
    end
```
**Sources:** [tests/rl/grpo/grpo_learner_test.py:183-200](), [tests/rl/ppo/ppo_learner_test.py:102-117]()

The data queue pattern uses `SimpleDataQueue` (backed by `tunix/rl/queue/data_queue.py`) to buffer batches ahead of consumer consumption, decoupling data ingestion from GPU/TPU rollout generation and training forward-backward passes.

---

## Micro-Batching and Gradient Accumulation

To handle memory constraints during rollout generation and gradient computation, `RLLearner` and `RLEngine` split large batch inputs into manageable micro-batches using slice utilities.

### Micro-Batch Operations

Functions in `tunix/rl/utils.py` orchestrate batch slicing and merging:
- `chunk_slices_by_size(stop, step)`: Yields slice objects `slice(i, min(i + step, stop))` for partitioning inputs [tunix/rl/utils.py:135-148]().
- `get_batch_slice(tree, batch_slice)`: Applies batch slicing across PyTree leaves along the first dimension [tunix/rl/utils.py:150-173]().
- `merge_micro_batches(batches)`: Concatenates micro-batch dictionaries back into a unified batch structure along the batch dimension [tunix/rl/utils.py:175-204]().

---

## Sequence Packing and Token Budgets

When training models under high concurrency or long sequence lengths, Tunix supports sequence packing to maximize TPU matrix unit utilization. 

- **Token Budget Validation**: `RLLearner.__init__` checks `max_seq_token_per_tpu` against rollout and response lengths [tunix/rl/rl_learner.py:109-128]():
  ```python
  rl_utils.validate_packing_budget(
      self._training_config.max_seq_token_per_tpu,
      getattr(r_config, "max_prompt_length", 1000000),
      getattr(algo_config, "max_response_length", None)
      or r_config.max_tokens_to_generate,
  )
  ```
  This ensures that maximal sequences fit within a single packed row or TPU memory budget without truncation errors.

**Sources:** [tunix/rl/rl_learner.py:109-128](), [tunix/rl/utils.py]()

---

## Algorithm Subclasses: `GRPOLearner` and `PPOLearner`

Concrete learner implementations extend `RLLearner` to implement algorithm-specific loss computations, advantage estimators, and iteration loops.

### `GRPOLearner`
`GRPOLearner` [tunix/rl/grpo/grpo_learner.py:133-143]() implements Group Relative Policy Optimization. It eliminates the separate value network, generating multiple completions ($G$) per prompt and normalizing advantages within each group.
- **Config (`GRPOConfig`)**: Configures `num_generations`, `beta`, `epsilon`, `loss_agg_mode`, and truncated importance sampling (`sampler_is`) [tunix/rl/grpo/grpo_learner.py:48-110]().

### `PPOLearner`
`PPOLearner` [tunix/rl/ppo/ppo_learner.py:118-131]() implements Proximal Policy Optimization using an actor-critic architecture. It relies on Generalized Advantage Estimation (GAE) via `compute_gae_advantages` and value function clipping.
- **Config (`PPOConfig`)**: Configures `gamma`, `gae_lambda`, `clip_range_value`, `kl_method`, and value loss coefficients [tunix/rl/ppo/ppo_learner.py:49-100]().

**Sources:** [tunix/rl/grpo/grpo_learner.py:48-143](), [tunix/rl/ppo/ppo_learner.py:49-131]()

---

