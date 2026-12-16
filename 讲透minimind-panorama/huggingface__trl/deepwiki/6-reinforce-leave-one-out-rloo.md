<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/trl · page 6 REINFORCE Leave-One-Out (RLOO) · fetched 2026-11-26 -->

# REINFORCE Leave-One-Out (RLOO)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/grpo_trainer.md](docs/source/grpo_trainer.md)
- [docs/source/rloo_trainer.md](docs/source/rloo_trainer.md)
- [tests/test_distillation_trainer.py](tests/test_distillation_trainer.py)
- [tests/test_grpo_trainer.py](tests/test_grpo_trainer.py)
- [tests/test_rloo_trainer.py](tests/test_rloo_trainer.py)
- [trl/trainer/distillation_trainer.py](trl/trainer/distillation_trainer.py)
- [trl/trainer/grpo_trainer.py](trl/trainer/grpo_trainer.py)
- [trl/trainer/rloo_trainer.py](trl/trainer/rloo_trainer.py)

</details>



## Purpose and Scope

This page documents the REINFORCE Leave-One-Out (RLOO) training method in TRL, an online reinforcement learning algorithm for language model post-training. RLOO uses a leave-one-out baseline for variance reduction in the REINFORCE algorithm, as described in the foundational paper [Back to Basics: Revisiting REINFORCE Style Optimization for Learning from Human Feedback in LLMs](https://huggingface.co/papers/2402.14740) [trl/trainer/rloo_trainer.py:114-116]().

**Scope**: This page provides a high-level parent overview of the `RLOOTrainer` architecture, reward function integration, and optimization strategy. Detailed parameter documentation, example launcher scripts, and comparative analysis are covered in [RLOO Configuration and Examples](#6.1). Low-level sampling primitives, generation buffering, and training utilities located in `trl/trainer/utils.py` are detailed in [Sampling, Buffering and Training Utilities](#6.2).

---

## Core Architecture and Code Mapping

The RLOO infrastructure centers on `RLOOTrainer`, which inherits from `_BaseTrainer` and integrates configuration via `RLOOConfig` [trl/trainer/rloo_trainer.py:59-61,112](). It coordinates model weight management, distributed training setup, and policy optimization.

### Diagram 1: RLOO Training Infrastructure and Code Entities
```mermaid
graph TB
    subgraph "Natural Language Space"
        BaseInfrastructure["Base Trainer Infrastructure"]
        ConfigLayer["Algorithm Configuration"]
        BatchingStrategy["Prompt Repeat Batching"]
    end

    subgraph "Code Entity Space"
        BaseTrainer["_BaseTrainer<br/>trl/trainer/base_trainer.py"]
        RLOOTrainer["RLOOTrainer<br/>trl/trainer/rloo_trainer.py"]
        RLOOConfig["RLOOConfig<br/>trl/trainer/rloo_config.py"]
        RepeatSampler["RepeatSampler<br/>trl/trainer/utils.py"]
    end

    BaseInfrastructure --> BaseTrainer
    BaseTrainer --> RLOOTrainer
    ConfigLayer --> RLOOConfig
    RLOOConfig --> RLOOTrainer
    BatchingStrategy --> RepeatSampler
    RepeatSampler --> RLOOTrainer
```
Sources: [trl/trainer/base_trainer.py](), [trl/trainer/rloo_trainer.py:59-112](), [trl/trainer/rloo_config.py:23-25](), [trl/trainer/utils.py:80]()

The trainer handles model initialization across string identifiers, pre-trained instances, or PEFT adapters [trl/trainer/rloo_trainer.py:136-148](). For deep details on configuration arguments, validation checks, and specific launcher scripts (such as `rloo_math`), see [RLOO Configuration and Examples](#6.1).

Sources: [trl/trainer/rloo_trainer.py:135-148]()

---

## Reward Integration and Training Loop

RLOO processes prompts by generating multiple completions per prompt using `RepeatSampler` [trl/trainer/rloo_trainer.py:62-63](). Rewards are computed via string model IDs, `PreTrainedModel` instances, or custom callables [trl/trainer/rloo_trainer.py:109]().

### Diagram 2: RLOO Workflow and Shared Utilities
```mermaid
graph TB
    subgraph "Natural Language Space"
        DatasetIteration["Iterable Dataset Replication"]
        RewardScoring["Reward and KL Computation"]
        LogitsComputation["Per-Token Log Probabilities"]
    end

    subgraph "Code Entity Space"
        RepeatDataset["repeat_iterable_dataset<br/>trl/trainer/utils.py"]
        ComputeRewards["_compute_rewards<br/>trl/trainer/rloo_trainer.py"]
        GetLogps["_get_per_token_logps_and_entropies<br/>trl/trainer/rloo_trainer.py"]
        FusedHead["add_fused_lm_head<br/>trl/trainer/utils.py"]
    end

    DatasetIteration --> RepeatDataset
    RepeatDataset --> ComputeRewards
    RewardScoring --> ComputeRewards
    LogitsComputation --> GetLogps
    GetLogps --> FusedHead
```
Sources: [trl/trainer/rloo_trainer.py:77-81](), [trl/trainer/utils.py]()

The core innovation of RLOO is the leave-one-out baseline calculation, which takes a group of $G$ completions and defines each completion's baseline as the average reward of all *other* completions in that group [trl/trainer/rloo_trainer.md:94-103](). For deep technical details on sampling primitives, buffering mechanics, selective log-softmax, and MFU computations, refer to [Sampling, Buffering and Training Utilities](#6.2).

Sources: [trl/trainer/rloo_trainer.md:94-103]()

---

## Algorithm Comparison: RLOO vs. GRPO

While both RLOO and Group Relative Policy Optimization (GRPO) operate as group-based on-policy RL algorithms without a learned critic network, they differ in advantage normalization and baseline computation:

- **GRPO**: Normalizes rewards across the group using mean and standard deviation, or global batch statistics [docs/source/grpo_trainer.md:68-79]().
- **RLOO**: Utilizes a leave-one-out mean baseline where each generated completion is evaluated relative to the average of the remaining $G-1$ completions in its prompt group [trl/trainer/rloo_trainer.md:94-103]().

For guidance on when to select RLOO over GRPO, along with benchmark results and example configurations, see [RLOO Configuration and Examples](#6.1).

Sources: [docs/source/grpo_trainer.md:68-79](), [trl/trainer/rloo_trainer.md:94-103]()

---

