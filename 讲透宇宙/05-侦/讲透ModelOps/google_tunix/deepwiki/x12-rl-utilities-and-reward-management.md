<!-- source: DeepWiki mcp.deepwiki.com · repo google/tunix · extra page RL Utilities and Reward Management · fetched 2026-11-28 -->

# RL Utilities and Reward Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/deepscaler/math_eval_nb.py](examples/deepscaler/math_eval_nb.py)
- [examples/rl/grpo/gsm8k/configs/gemma3_12b.yaml](examples/rl/grpo/gsm8k/configs/gemma3_12b.yaml)
- [examples/rl/grpo/gsm8k/configs/gemma3_1b.yaml](examples/rl/grpo/gsm8k/configs/gemma3_1b.yaml)
- [examples/rl/grpo/gsm8k/configs/gemma3_4b.yaml](examples/rl/grpo/gsm8k/configs/gemma3_4b.yaml)
- [tests/rl/grpo/grpo_learner_test.py](tests/rl/grpo/grpo_learner_test.py)
- [tests/rl/ppo/ppo_helpers_test.py](tests/rl/ppo/ppo_helpers_test.py)
- [tests/rl/ppo/ppo_learner_test.py](tests/rl/ppo/ppo_learner_test.py)
- [tests/rl/reward_manager_test.py](tests/rl/reward_manager_test.py)
- [tests/rl/rl_cluster_test.py](tests/rl/rl_cluster_test.py)
- [tests/rl/rl_learner_test.py](tests/rl/rl_learner_test.py)
- [tests/rl/rl_utils_test.py](tests/rl/rl_utils_test.py)
- [tests/utils/math_utils_test.py](tests/utils/math_utils_test.py)
- [tunix/cli/reward_fn/gsm8k.py](tunix/cli/reward_fn/gsm8k.py)
- [tunix/cli/reward_fn/simple_math.py](tunix/cli/reward_fn/simple_math.py)
- [tunix/rl/grpo/grpo_learner.py](tunix/rl/grpo/grpo_learner.py)
- [tunix/rl/ppo/ppo_learner.py](tunix/rl/ppo/ppo_learner.py)
- [tunix/rl/reward_manager.py](tunix/rl/reward_manager.py)
- [tunix/rl/rl_cluster.py](tunix/rl/rl_cluster.py)
- [tunix/rl/rl_learner.py](tunix/rl/rl_learner.py)
- [tunix/rl/utils.py](tunix/rl/utils.py)
- [tunix/utils/math_rewards.py](tunix/utils/math_rewards.py)
- [tunix/utils/math_utils.py](tunix/utils/math_utils.py)

</details>



This page documents the utility functions and reward management infrastructure that support reinforcement learning (RL) training in Tunix. These components handle reward computation, built-in reward scoring (such as mathematical evaluation), batch processing, weight sharing detection, memory management, and metrics buffering. For overall RL training orchestration, see [RLLearner Base and Training Orchestration](#4.2.4). For model management across device meshes, see [RLCluster Architecture and Model Management](#4.2.1).

---

## Reward Management System

The reward management system provides a flexible, extensible interface for computing and aggregating rewards from multiple scorers during RL training.

### Reward Function Interface

Reward functions follow a standardized callable signature defined in `tunix/rl/rl_learner.py` [tunix/rl/rl_learner.py:44]():

```python
RewardFn = Callable[..., List[float]]
```

Reward functions accept prompts, completions, and optional keyword arguments, returning a list of scalar float rewards corresponding to each prompt-completion pair.

Sources: [tunix/rl/rl_learner.py:44]()

### Reward Computation and Aggregation Flow

Diagram Title: "Reward Manager and Learner Code Mapping"
```mermaid
graph TB
    Prompts["Prompts<br/>(List[str])"]
    Completions["Completions<br/>(List[str])"]
    
    subgraph "RLLearner"
        ComputeRewards["RLLearner._compute_rewards<br/>tunix/rl/rl_learner.py"]
    end
    
    subgraph "Reward Managers"
        AbstractRM["AbstractRewardManager<br/>tunix/rl/reward_manager.py:45-90"]
        SeqRM["SequenceRewardManager<br/>tunix/rl/reward_manager.py:92-192"]
    end
    
    subgraph "Reward Functions"
        MathReward["math_reward<br/>tunix/utils/math_rewards.py:26-106"]
        CustomReward["Custom RewardFn"]
    end
    
    Prompts --> ComputeRewards
    Completions --> ComputeRewards
    ComputeRewards -->|Calls| AbstractRM
    AbstractRM -->|Inherited by| SeqRM
    SeqRM -->|Iterates reward_fns| MathReward
    SeqRM -->|Iterates reward_fns| CustomReward
    MathReward -->|Returns List[float]| SeqRM
    CustomReward -->|Returns List[float]| SeqRM
    SeqRM -->|Returns dict| ComputeRewards
```

Sources: [tunix/rl/rl_learner.py:162-206](), [tunix/rl/reward_manager.py:45-192]()

### Reward Manager Implementation

The base class `AbstractRewardManager` in `tunix/rl/reward_manager.py` defines the initialization and calling contract [tunix/rl/reward_manager.py:45-90]():

- `__init__(self, reward_fns, algo_config)` [tunix/rl/reward_manager.py:48-69](): Validates that at least one reward function is provided and stores the configuration.
- `__call__(self, prompts, completions, **kwargs)` [tunix/rl/reward_manager.py:71-89](): Abstract method implemented by concrete managers.

`SequenceRewardManager` (registered under the name `"sequence-level"`) implements sequence-level reward accumulation [tunix/rl/reward_manager.py:92-192]():
- Inspects signature parameters of each `reward_fn` against `algo_config` [tunix/rl/reward_manager.py:132-146]().
- Evaluates each function over the batch [tunix/rl/reward_manager.py:148-162]().
- Aggregates metrics via `_prepare_log_metrics()` and sums multi-reward outputs [tunix/rl/reward_manager.py:165-174]().

Sources: [tunix/rl/reward_manager.py:45-192]()

---

## Built-In Reward Functions and Math Evaluation Utilities

Tunix includes specialized reward functions and evaluation utils for domain-specific tasks, particularly mathematical reasoning (e.g., GSM8K and DeepScaler math benchmarks).

### Math Reward Function (`deepscaler_math`)

The `math_reward` function registered under `"deepscaler_math"` in `tunix/utils/math_rewards.py` implements the reward protocol for math tasks [tunix/utils/math_rewards.py:26-106]():
- Strips thought delimiters (`</think>`) from completions [tunix/utils/math_rewards.py:48-51]().
- Extracts answers using `math_utils.extract_answer()` [tunix/utils/math_rewards.py:53]().
- Parses ground truth answers and handles LaTeX formatting (`\boxed`) [tunix/utils/math_rewards.py:60-79]().
- Grades correctness using `math_utils.grade_answer_mathd()`, `sympy`, or special handling [tunix/utils/math_rewards.py:90-96]().
- Returns a float reward of `1.0` for correct answers and `0.0` otherwise [tunix/utils/math_rewards.py:99-105]().

Sources: [tunix/utils/math_rewards.py:26-106]()

---

## Batch Processing Utilities

Batch processing utilities handle micro-batching, slicing, validation, and merging for RL data pipelines.

### Batch Size Configuration and Validation

The `RLTrainingConfig` dataclass in `tunix/common/configs.py` (and referenced in `RLEngine`) defines batch parameters:
- `mini_batch_size`: Batch size for optimizer updates.
- `train_micro_batch_size`: Micro-batch size for gradient accumulation.
- `rollout_micro_batch_size`: Micro-batch size for rollout generation.
- `compute_logps_micro_batch_size`: Micro-batch size for log probability evaluation.

Validation utility functions in `tunix/rl/utils.py` ensure structural correctness:
- `is_positive_integer(value, name)` [tunix/rl/utils.py:44-57](): Validates that integers are strictly positive while rejecting boolean types.
- `check_divisibility(small_size, big_size, ...)` [tunix/rl/utils.py:59-70](): Verifies alignment between micro-batch and mini-batch sizes.

Sources: [tunix/rl/utils.py:44-70]()

### Micro-Batch Operations

Three primary helper functions in `tunix/rl/utils.py` manage data chunking and merging:
1. `chunk_slices_by_size(stop, step)` [tunix/rl/utils.py:135-148](): Yields `slice` objects of maximum length `step` up to `stop`.
2. `get_batch_slice(tree, batch_slice)` [tunix/rl/utils.py:150-173](): Slices array leaves in a PyTree along the leading batch dimension using `jax.tree_util.tree_map`.
3. `merge_micro_batches(batches)` [tunix/rl/utils.py:175-205](): Concatenates a sequence of micro-batch dictionaries along the batch dimension (`np.concatenate` for arrays, `itertools.chain` for lists).

Sources: [tunix/rl/utils.py:135-205]()

---

## Weight Sharing Detection

Weight sharing detection determines whether distinct models or roles within `RLEngine` share underlying parameter tensors, enabling memory optimization.

### Weight Sharing Functions and Backbone Mapping

Diagram Title: "Weight Sharing and Backbone Detection"
```mermaid
graph TB
    subgraph "tunix/rl/utils.py"
        IsSameState["_is_same_state(s1, s2)"]
        IsSharingWeights["is_sharing_weights(m1, m2)"]
        IsSharingBackbone["is_sharing_backbone(m1, m2)"]
    end
    
    subgraph "tunix/rl/rl_cluster.py"
        InitSharingMap["RLEngine._init_backbone_sharing_map"]
    end
    
    IsSharingWeights -->|Calls| IsSameState
    IsSharingBackbone -->|Filters LoRAParam| IsSameState
    InitSharingMap -->|Checks role meshes| IsSharingBackbone
```

Sources: [tunix/rl/utils.py:101-133](), [tunix/rl/rl_cluster.py:160-185]()

Functions defined in `tunix/rl/utils.py`:
- `_is_same_state(s1, s2)` [tunix/rl/utils.py:101-109](): Validates tensor reference identity (`x is y`) across state leaves.
- `is_sharing_weights(m1, m2)` [tunix/rl/utils.py:112-123](): Compares complete states of models `m1` and `m2`.
- `is_sharing_backbone(m1, m2)` [tunix/rl/utils.py:125-133](): Compares model states excluding `nnx.LoRAParam`, allowing actor and reference models to share base weights while maintaining distinct adapters.

`RLEngine._init_backbone_sharing_map()` in `tunix/rl/rl_cluster.py` populates the backbone sharing map based on mesh alignment between `ACTOR`, `ROLLOUT`, and `REFERENCE` roles [tunix/rl/rl_cluster.py:160-185]().

Sources: [tunix/rl/utils.py:101-133](), [tunix/rl/rl_cluster.py:160-185]()

---

## Memory Management

Memory management utilities control parameter placement and offloading across device HBM and host memory.

### Memory Kind Placement

The `put_params_on_memory_kind(params, memory_kind)` function in `tunix/rl/utils.py` transfers parameter PyTrees between memory spaces [tunix/rl/utils.py:207-224]():
- Supported kinds: `"device"`, `"pinned_host"`, `"unpinned_host"` [tunix/rl/utils.py:212-216]().
- Preserves existing sharding structures while updating the target memory tier [tunix/rl/utils.py:223]().

`RLEngine` integrates CPU offloading via `ClusterConfig.offload_to_cpu`, moving inactive models (such as reference or reward models) to host memory (`pinned_host`) to conserve accelerator HBM [tunix/rl/rl_cluster.py:87-142]().

Sources: [tunix/rl/utils.py:207-224](), [tunix/rl/rl_cluster.py:87-142]()

---

## Critic Model Creation

For algorithms like PPO that require a value function, Tunix provides utility constructors to derive critic models from actor architectures.

The `create_critic_model()` function and `TransformerWithScoreHead` class in `tunix/rl/utils.py` handle this [tunix/rl/utils.py:227-250]():
- Copies the actor model graph and state structure [tunix/rl/utils.py:231-235]().
- Replaces the language modeling head (`lm_head`) with a linear score head projecting hidden states to a scalar dimension (`[B, T, 1]`) [tunix/rl/utils.py:236-250]().

Sources: [tunix/rl/utils.py:227-250]()

---

## PyTree Utilities

Tunix uses helper functions to inspect and serialize model and data states:
- `to_flat_dict(tree)` [tunix/rl/utils.py:72-78](): Flattens an NNX State or PyTree into a dictionary with tuple path keys.
- `get_pytree_mesh_info(tree)` [tunix/rl/utils.py:81-98](): Extracts and validates the uniform JAX `Mesh` across all sharded leaves in a PyTree.

Sources: [tunix/rl/utils.py:72-98]()

---

