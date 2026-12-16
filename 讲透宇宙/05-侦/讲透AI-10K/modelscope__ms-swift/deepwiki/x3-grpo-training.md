<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/ms-swift · extra page GRPO Training · fetched 2026-11-19 -->

# GRPO Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/Instruction/GRPO/AdvancedResearch/CHORD.md](docs/source/Instruction/GRPO/AdvancedResearch/CHORD.md)
- [docs/source/Instruction/GRPO/AdvancedResearch/GSPO.md](docs/source/Instruction/GRPO/AdvancedResearch/GSPO.md)
- [docs/source/Instruction/GRPO/AdvancedResearch/index.rst](docs/source/Instruction/GRPO/AdvancedResearch/index.rst)
- [docs/source/Instruction/GRPO/DeveloperGuide/loss_types.md](docs/source/Instruction/GRPO/DeveloperGuide/loss_types.md)
- [docs/source/Instruction/GRPO/DeveloperGuide/multi_turn.md](docs/source/Instruction/GRPO/DeveloperGuide/multi_turn.md)
- [docs/source/Instruction/GRPO/GetStarted/GRPO.md](docs/source/Instruction/GRPO/GetStarted/GRPO.md)
- [docs/source/Megatron-SWIFT/GRPO.md](docs/source/Megatron-SWIFT/GRPO.md)
- [docs/source_en/Instruction/GRPO/AdvancedResearch/CHORD.md](docs/source_en/Instruction/GRPO/AdvancedResearch/CHORD.md)
- [docs/source_en/Instruction/GRPO/AdvancedResearch/GSPO.md](docs/source_en/Instruction/GRPO/AdvancedResearch/GSPO.md)
- [docs/source_en/Instruction/GRPO/AdvancedResearch/index.rst](docs/source_en/Instruction/GRPO/AdvancedResearch/index.rst)
- [docs/source_en/Instruction/GRPO/DeveloperGuide/loss_types.md](docs/source_en/Instruction/GRPO/DeveloperGuide/loss_types.md)
- [docs/source_en/Instruction/GRPO/DeveloperGuide/multi_turn.md](docs/source_en/Instruction/GRPO/DeveloperGuide/multi_turn.md)
- [docs/source_en/Instruction/GRPO/GetStarted/GRPO.md](docs/source_en/Instruction/GRPO/GetStarted/GRPO.md)
- [docs/source_en/Megatron-SWIFT/GRPO.md](docs/source_en/Megatron-SWIFT/GRPO.md)
- [examples/train/grpo/internal/chord.sh](examples/train/grpo/internal/chord.sh)
- [examples/train/grpo/internal/gspo.sh](examples/train/grpo/internal/gspo.sh)
- [examples/train/grpo/plugin/deepeyes/deepeyes_plugin.py](examples/train/grpo/plugin/deepeyes/deepeyes_plugin.py)
- [swift/megatron/trainers/gkd_trainer.py](swift/megatron/trainers/gkd_trainer.py)
- [swift/megatron/trainers/grpo_trainer.py](swift/megatron/trainers/grpo_trainer.py)
- [swift/megatron/trainers/rollout_mixin.py](swift/megatron/trainers/rollout_mixin.py)
- [swift/pipelines/infer/rollout.py](swift/pipelines/infer/rollout.py)
- [swift/rlhf_trainers/gkd_trainer.py](swift/rlhf_trainers/gkd_trainer.py)
- [swift/rlhf_trainers/grpo_trainer.py](swift/rlhf_trainers/grpo_trainer.py)
- [swift/rlhf_trainers/rollout_mixin.py](swift/rlhf_trainers/rollout_mixin.py)
- [swift/rlhf_trainers/utils.py](swift/rlhf_trainers/utils.py)
- [swift/rlhf_trainers/vllm_client.py](swift/rlhf_trainers/vllm_client.py)
- [swift/utils/import_utils.py](swift/utils/import_utils.py)
- [tests/train/test_vllm_weight_sync.py](tests/train/test_vllm_weight_sync.py)
- [tests/utils/test_import_utils.py](tests/utils/test_import_utils.py)

</details>



## Purpose and Scope

This page documents the implementation of GRPO (Group Relative Policy Optimization) and its variant algorithms (DAPO, GSPO, SAPO, CISPO, CHORD, RLOO, REINFORCE++) within `ms-swift`. It covers the training objective, the dual-backend trainer architecture (Transformers via `GRPOTrainer` and Megatron via `MegatronGRPOTrainer`), colocate versus asynchronous vLLM rollout deployment modes, advantage computation mechanics, multi-turn rollout scheduling via `MultiTurnScheduler`, key hyperparameters, reward function plugin integration, and logged training metrics.

Sources: [swift/rlhf_trainers/grpo_trainer.py:83-90](), [swift/megatron/trainers/grpo_trainer.py:39-44](), [docs/source_en/Instruction/GRPO/GetStarted/GRPO.md:1-22]()

---

## Algorithm Overview

GRPO eliminates the separate value model used in PPO by employing a group-level relative advantage baseline. For each prompt, `G` completions are sampled, and the advantage of each completion is computed by standardizing its reward against the group mean and standard deviation.

**GRPO Objective Function:**

$$\mathcal{J}_{GRPO}(\theta) = \mathbb{E}_{[q \sim P(Q), \{o_i\}_{i=1}^G \sim \pi_{\theta_{old}}]} \frac{1}{G} \sum_{i=1}^G \frac{1}{|o_i|} \sum_{t=1}^{|o_i|} \left\{ \min\left[\frac{\pi_\theta}{\pi_{\theta_{old}}} \hat{A}_{i,t}, \text{clip}\left(\frac{\pi_\theta}{\pi_{\theta_{old}}}, 1-\varepsilon, 1+\varepsilon\right) \hat{A}_{i,t}\right] - \beta \mathbb{D}_{KL}[\pi_\theta || \pi_{ref}] \right\}$$

**Advantage Function:**

$$\hat{A}_{i,t} = \frac{R_i - \text{mean}(\{R_j\}_{j=1}^G)}{\text{std}(\{R_j\}_{j=1}^G)}$$

**Training Loop Phases:**
1. **Rollout Generation** — Sample `G` completions per prompt using the current policy engine (`vLLM` or `Transformers`) [docs/source_en/Instruction/GRPO/GetStarted/GRPO.md:27-45]().
2. **Reward Scoring** — Score each completion via synchronous or asynchronous reward functions/models [docs/source_en/Instruction/GRPO/GetStarted/GRPO.md:46-60]().
3. **Advantage Computation** — Standardize rewards within the group to derive per-token advantages `\hat{A}_{i,t}` [docs/source_en/Instruction/GRPO/GetStarted/GRPO.md:61-73]().
4. **Policy Update** — Apply clipped surrogate objective with reference KL divergence penalty [docs/source_en/Instruction/GRPO/GetStarted/GRPO.md:74-106]().

Sources: [docs/source/Instruction/GRPO/GetStarted/GRPO.md:7-22](), [docs/source_en/Instruction/GRPO/GetStarted/GRPO.md:7-22]()

---

## Trainer Architecture & Code Mapping

The GRPO training subsystem bridges high-level reinforcement learning abstractions with concrete trainer classes across standard Hugging Face Transformers and Megatron-LM backends.

### Diagram: GRPO Trainer Class Hierarchy (Code Entity Space)
Title: "GRPO Trainer Class Hierarchy and Mixins"

```mermaid
graph TD
  HFGRPOTrainer["HFGRPOTrainer\n(trl.GRPOTrainer)"]
  SwiftMixin["SwiftMixin\n(swift/trainers/mixin.py)"]
  RolloutTrainerMixin["RolloutTrainerMixin\n(swift/rlhf_trainers/rollout_mixin.py)"]
  GRPOTrainer["GRPOTrainer\n(swift/rlhf_trainers/grpo_trainer.py)"]

  MegatronRLHFTrainer["MegatronRLHFTrainer\n(swift/megatron/trainers/rlhf_mixin.py)"]
  MegatronRolloutMixin["MegatronRolloutMixin\n(swift/megatron/trainers/rollout_mixin.py)"]
  MegatronGRPOTrainer["MegatronGRPOTrainer\n(swift/megatron/trainers/grpo_trainer.py)"]

  HFGRPOTrainer --> GRPOTrainer
  SwiftMixin --> GRPOTrainer
  RolloutTrainerMixin --> GRPOTrainer

  MegatronRLHFTrainer --> MegatronGRPOTrainer
  MegatronRolloutMixin --> MegatronGRPOTrainer
```

Sources: [swift/rlhf_trainers/grpo_trainer.py:83-90](), [swift/megatron/trainers/grpo_trainer.py:39-44](), [swift/rlhf_trainers/rollout_mixin.py:90-99]()

---

## Rollout Modes: Colocate vs Async vLLM

GRPO supports two rollout deployment modes managed by `--vllm_mode` [docs/source_en/Instruction/GRPO/GetStarted/GRPO.md:119-203]():

| Aspect | Colocate (Internal) Mode | Server (Async/External) Mode |
|---|---|---|
| `--vllm_mode` value | `colocate` | `server` |
| GPU Resource Allocation | Training and vLLM share the same physical GPUs | Dedicated inference worker processes/GPUs |
| Weight Synchronization | In-process weight copy/broadcast via `_move_model_to_vllm` | HTTP/NCCL weight push via `VLLMInferClient` [swift/rlhf_trainers/vllm_client.py:72-106]() |
| Startup Command | `--use_vllm true --vllm_mode colocate` | `swift rollout` + `--vllm_mode server` |
| LoRA Weight Sync | Supported via `--vllm_enable_lora true` | Supported via `--vllm_enable_lora true` |

### Colocate Mode Memory Optimization

To prevent Out-Of-Memory (OOM) errors when sharing GPUs between training and vLLM in colocate mode:
- `--vllm_gpu_memory_utilization` — Limits the fraction of GPU memory allocated to the vLLM KV cache [docs/source_en/Instruction/GRPO/GetStarted/GRPO.md:132-132]().
- `--sleep_level 1` — Puts the vLLM engine to sleep during the backpropagation phase to reclaim memory [docs/source_en/Instruction/GRPO/GetStarted/GRPO.md:134-139]().
- `--offload_optimizer true` / `--offload_model true` — Offloads optimizer states or model weights during inference [docs/source_en/Instruction/GRPO/GetStarted/GRPO.md:141-146]().
- `--vllm_tensor_parallel_size` — Configures tensor parallelism for vLLM [docs/source_en/Instruction/GRPO/GetStarted/GRPO.md:148-152]().

### Async Mode Rollout Pipeline Data Flow

### Diagram: Rollout and Scoring Pipeline (Code Entity Space)
Title: "Rollout Execution and Scoring Pipeline"

```mermaid
sequenceDiagram
  participant DataLoader as "DataLoader\n(get_train_dataloader)"
  participant Mixin as "RolloutTrainerMixin\n(_generate_and_score_completions)"
  participant Rollout as "RolloutTrainerMixin\n(_rollout_samples)"
  participant Client as "VLLMInferClient\n(vllm_client.py)"
  participant Engine as "vLLM Engine\n(RolloutInferRequest)"
  participant ORM as "Reward Functions\n(resolve_reward_funcs)"

  DataLoader->>Mixin: "inputs"
  Mixin->>Rollout: "_rollout_samples(inputs)"
  Rollout->>Client: "infer(infer_requests)"
  Client->>Engine: "POST /infer/"
  Engine-->>Client: "RolloutOutput (completions, logprobs)"
  Client-->>Rollout: "rollout responses"
  Rollout->>ORM: "score_completions(samples)"
  ORM-->>Mixin: "scored completions & advantages"
```

Sources: [swift/rlhf_trainers/rollout_mixin.py:123-156](), [swift/rlhf_trainers/grpo_trainer.py:113-117](), [swift/rlhf_trainers/vllm_client.py:142-168]()

---

## Advantage Computation and Algorithm Variants

`ms-swift` supports several advanced GRPO policy optimization algorithms through configuration flags in `GRPOConfig` and `MegatronArguments`:

| Variant | Algorithm Name | Key Parameters / Configuration | Source File Reference |
|---|---|---|---|
| **GRPO** | Group Relative Policy Optimization | `beta`, `num_generations` | [swift/megatron/trainers/grpo_trainer.py:76-78]() |
| **DAPO** | Dynamic Adaptive Policy Optimization | `dynamic_sample=True`, `max_resample_times`, `overlong_filter` | [swift/megatron/trainers/grpo_trainer.py:98-101]() |
| **SAPO** | Soft Adaptive Policy Optimization | `tau_pos`, `tau_neg` | [swift/megatron/trainers/grpo_trainer.py:85-87]() |
| **GSPO** | Group Sequence Preference Optimization | Custom sequence-level margin loss | `examples/train/grpo/internal/gspo.sh` |
| **CISPO** | Constrained Iterative Soft Policy Optimization | Window-normalized loss types (`cispo`) | [swift/rlhf_trainers/grpo_trainer.py:78-80]() |
| **CHORD** | Chain-of-Reasoning Distillation | `compute_chord_loss`, `chord_sft_dataset` | [swift/rlhf_trainers/grpo_trainer.py:58-59]() |
| **RLOO** | REINFORCE Leave-One-Out | `advantage_estimator='rloo'` | [swift/megatron/trainers/grpo_trainer.py:105-105]() |
| **REINFORCE++** | Improved REINFORCE baseline | `advantage_estimator='reinforce++'` | [swift/megatron/trainers/grpo_trainer.py:105-105]() |

Sources: [swift/megatron/trainers/grpo_trainer.py:75-115](), [swift/rlhf_trainers/grpo_trainer.py:78-81]()

---

## MultiTurnScheduler and Multi-Turn Training

For multi-turn conversational RLHF, the `MultiTurnScheduler` coordinates turn generation, environment interaction, and state transitions [swift/rollout/multi_turn.py:35-35]().

**Key Component Responsibilities:**
- `check_finished` — Inspects rollout stop criteria (e.g., maximum turns or termination tokens) [docs/source_en/Instruction/GRPO/DeveloperGuide/multi_turn.md:75-96]().
- `step` — Advances dialogue state and builds subsequent `RolloutInferRequest` objects [docs/source_en/Instruction/GRPO/DeveloperGuide/multi_turn.md:55-74]().
- `on_turn_end` — Invokes environment hooks (e.g., tool execution or code interpreter feedback) [docs/source_en/Instruction/GRPO/DeveloperGuide/multi_turn.md:40-53]().

Sources: [docs/source_en/Instruction/GRPO/DeveloperGuide/multi_turn.md:27-97](), [swift/rollout/multi_turn.py:35-35]()

---

## Key Hyperparameters

| Parameter | Default | Description |
|---|---|---|
| `num_generations` (`G`) | 8 | Number of completions sampled per input prompt [swift/megatron/trainers/grpo_trainer.py:76-76](). |
| `beta` | 0.04 | KL divergence penalty coefficient relative to the reference model [swift/megatron/trainers/grpo_trainer.py:78-78](). |
| `vllm_mode` | `colocate` | Rollout execution mode (`colocate` or `server`). |
| `max_completion_length` | None | Maximum token length allowed per generated completion [swift/megatron/trainers/rollout_mixin.py:137-137](). |
| `temperature` | 1.0 | Sampling temperature governing rollout diversity [swift/megatron/trainers/rollout_mixin.py:136-136](). |
| `epsilon` | 0.2 | Clipping parameter for PPO policy ratio bounds [swift/megatron/trainers/grpo_trainer.py:80-80](). |
| `advantage_estimator` | `group` | Advantage estimation method (`group`, `rloo`, `reinforce++`) [swift/megatron/trainers/grpo_trainer.py:105-105](). |

Sources: [swift/megatron/trainers/grpo_trainer.py:67-133](), [swift/megatron/trainers/rollout_mixin.py:126-152]()

---

## Reward Functions and External Plugins

Reward functions are managed through the `orms` registry and resolved via `--reward_funcs`.

- **`ORM`**: Synchronous base class where `__call__` accepts completions and dataset columns [examples/train/grpo/plugin/plugin.py:39-39]().
- **`AsyncORM`**: Asynchronous base class for network- or API-bound reward scoring [examples/train/grpo/plugin/plugin.py:14-14]().

### Custom External Plugins
Users can register custom reward logic via external Python files without altering core library code:
```python
from swift.rewards import ORM, orms

class CustomORM(ORM):
    def __call__(self, completions, target, **kwargs) -> List[float]:
        # Compute custom reward scores
        return [1.0 if c == target else 0.0 for c in completions]

orms['custom_reward'] = CustomORM
```

Sources: [examples/train/grpo/plugin/plugin.py:23-52](), [swift/rlhf_trainers/grpo_trainer.py:41-41]()

---

## Logged Metrics

During GRPO training, the trainer automatically tracks and logs the following metrics:

| Metric Name | Description |
|---|---|
| `completions/mean_length` | Average token length of generated completions [docs/source_en/Instruction/GRPO/GetStarted/GRPO.md:246-246](). |
| `reward/{func_name}/mean` | Mean reward value evaluated by specific reward function [docs/source_en/Instruction/GRPO/GetStarted/GRPO.md:250-250](). |
| `reward` | Combined weighted average reward across all functions [docs/source_en/Instruction/GRPO/GetStarted/GRPO.md:253-253](). |
| `reward_std` | Standard deviation of rewards within the rollout batch [docs/source_en/Instruction/GRPO/GetStarted/GRPO.md:254-254](). |
| `kl` | Computed KL divergence between active policy and reference model [docs/source_en/Instruction/GRPO/GetStarted/GRPO.md:255-255](). |

Sources: [docs/source_en/Instruction/GRPO/GetStarted/GRPO.md:246-255]()

---

