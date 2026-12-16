<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRLHF/OpenRLHF · page 11 Glossary · fetched 2026-11-26 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [openrlhf/models/actor.py](openrlhf/models/actor.py)
- [openrlhf/models/model.py](openrlhf/models/model.py)
- [openrlhf/models/utils.py](openrlhf/models/utils.py)
- [openrlhf/trainer/ppo_utils/experience_maker.py](openrlhf/trainer/ppo_utils/experience_maker.py)
- [tests/test_kl_estimator_gradient.py](tests/test_kl_estimator_gradient.py)

</details>



This glossary defines codebase-specific terms, abbreviations, and domain concepts used within OpenRLHF. It provides a mapping between reinforcement learning (RL) theory and the specific implementation details in the code.

## 1. Core Abstractions

### Agent Execution Paradigm
The unified design pattern that treats every training scenario (PPO, REINFORCE++, GRPO) as an interaction between an agent and an environment [README.md:31-43](). It ensures that the same code path is used for both simple single-turn generation and complex multi-turn interactions. OpenRLHF is the first framework to implement this unified paradigm to ensure consistency between generation and training [README.md:109-116]().

*   **AgentExecutorBase**: The abstract base class for all execution logic, ensuring a "Token-in-Token-out" interface across algorithms [openrlhf/utils/agent.py:12-15]().
*   **MultiTurnAgentExecutor**: Manages complex environment interactions and multi-step reasoning, including Vision-Language Models (VLM) [openrlhf/utils/agent.py:31-35]().
*   **AgentInstanceBase**: Abstract base for environment logic (e.g., `reset`, `step`) [openrlhf/utils/agent.py:18-28]().

### Strategy
A design pattern used to abstract distributed training backends, specifically DeepSpeed. The `DeepspeedStrategy` class manages ZeRO stages, gradient accumulation, and model partitioning.

*   **DeepspeedStrategy**: Handles the initialization of DeepSpeed engines, coordination of distributed barriers, and creation of optimizers/dataloaders [openrlhf/trainer/ray/ppo_actor.py:19-25](). It abstracts configurations like ZeRO-3, deepcompile, and RingAttention [README.md:97-99]().

Sources: [README.md:31-116](), [openrlhf/trainer/ray/ppo_actor.py:19-25](), [openrlhf/utils/agent.py:12-35]()

---

## 2. Distributed Components (Ray & vLLM)

OpenRLHF uses a distributed actor-based architecture to scale models beyond the memory of a single GPU [README.md:79-85]().

### RayActorGroup
A management class that orchestrates a group of Ray actors (e.g., multiple Actor models or multiple Reward models) across a cluster [openrlhf/trainer/ray/launcher.py:33](). It handles parallel remote calls via methods like `async_run_method_batch` [openrlhf/trainer/ppo_utils/experience_maker.py:102]().

### vLLM Engine
The high-performance inference engine used for sample generation. It is wrapped by Ray actors to enable Auto Tensor Parallelism (AutoTP) and Pipeline Parallelism (PP) [README.md:94-98](). Weight updates are performed via a specialized synchronization group between DeepSpeed rank 0 and vLLM ranks [openrlhf/trainer/ray/ppo_actor.py:110-123]().

### Hybrid Engine
A scheduling mechanism where GPU resources are shared between training and inference. Actor model weights are synchronized from the training engine (DeepSpeed) to the inference engine (vLLM) after training steps [README.md:90-93](). This is managed within `ActorPPOTrainer` which initializes a vLLM sync group [openrlhf/trainer/ray/ppo_actor.py:110-153]().

**Natural Language to Code Mapping: Distributed Orchestration**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Distributed Controller"]
        B["Inference Engine"]
        C["Model Sharding"]
    end

    subgraph "Code Entity Space"
        A1["ActorPPOTrainer"]
        B1["vllm_engines"]
        C1["RayActorGroup"]
        D1["DeepspeedStrategy"]
    end

    A --- A1
    B --- B1
    C --- C1
    C --- D1

    A1 -- "orchestrates" --> C1
    C1 -- "manages" --> B1
    A1 -- "calls" --> B1
    A1 -- "uses" --> D1
```
Sources: [README.md:79-98](), [openrlhf/trainer/ppo_utils/experience_maker.py:102](), [openrlhf/trainer/ray/ppo_actor.py:110-153](), [openrlhf/trainer/ray/launcher.py:33]()

---

## 3. RL Training Terms

### Experience
A dataclass representing a batch of data collected during the rollout phase, used for policy optimization. It contains trajectories, log-probabilities, and advantage estimates [openrlhf/trainer/ppo_utils/experience.py:10]().

| Field | Description | Code Pointer |
| :--- | :--- | :--- |
| `sequences` | Token IDs for prompt + response | [openrlhf/trainer/ppo_utils/experience_maker.py:124]() |
| `action_log_probs` | Log $\pi_\theta(a|s)$ of current policy | [openrlhf/trainer/ppo_utils/experience_maker.py:154]() |
| `values` | Critic's estimate of state value $V(s)$ | [openrlhf/trainer/ppo_utils/experience_maker.py:166]() |
| `advantages` | Estimated advantage $\hat{A}(s,a)$ | [openrlhf/trainer/ppo_utils/experience_maker.py:95]() |
| `mm_train_inputs` | Multimodal tensors for VLM training | [openrlhf/trainer/ppo_utils/experience_maker.py:133]() |

### RemoteExperienceMaker
The component responsible for dispatching prompts to different model groups (Actor, Critic, Reward, Reference) to compute the components of an `Experience` [openrlhf/trainer/ppo_utils/experience_maker.py:19-42](). It handles sequence-length balancing for dynamic batching via `get_seqlen_balanced_partitions` [openrlhf/trainer/ppo_utils/experience_maker.py:65]().

### Importance Sampling Correction
Techniques used to stabilize off-policy training by correcting the ratio between the sampling policy (often vLLM) and the current training policy. This is configured in `PolicyLoss` via parameters like `enable_vllm_is_correction` [openrlhf/trainer/ray/ppo_actor.py:76-88]().

### Async Training
A mode enabled via `--train.async_enable` that decouples experience generation from training [README.md:64-65](). It uses a `VLLMLock` to ensure weight broadcasts do not overlap with generation [openrlhf/trainer/ppo_trainer_async.py:19-35]().

Sources: [openrlhf/trainer/ppo_utils/experience_maker.py:19-166](), [openrlhf/trainer/ray/ppo_actor.py:76-88](), [openrlhf/trainer/ppo_trainer_async.py:19-35](), [openrlhf/trainer/ppo_utils/experience.py:10]()

---

## 4. Model Types

OpenRLHF categorizes models based on their role in the RLHF pipeline:

1.  **Actor**: The policy $\pi_\theta$ being trained. Implemented in the `Actor` class, which supports LoRA, 4-bit quantization, and VLM (Vision-Language Model) support [openrlhf/models/actor.py:54-94]().
2.  **Critic**: The value function $V_\phi(s)$ used to reduce variance in PPO. Loaded via `get_llm_for_sequence_regression` with `model_type="critic"` [openrlhf/models/model.py:82]().
3.  **Reward Model (RM)**: A model that provides a scalar score for a prompt-response pair. Loaded via `get_llm_for_sequence_regression` with `model_type="reward"` [openrlhf/models/model.py:80]().
4.  **Reference Model**: A frozen copy of the initial policy used to compute KL divergence, preventing the Actor from drifting too far from the base model [openrlhf/trainer/ppo_utils/experience_maker.py:182]().

**Natural Language to Code Mapping: Model Roles**

```mermaid
graph LR
    subgraph "Natural Language Space"
        P["Policy"]
        V["Value Function"]
        R["Reward Scorer"]
    end

    subgraph "Code Entity Space"
        P1["Actor class"]
        V1["get_llm_for_sequence_regression(model_type='critic')"]
        R1["get_llm_for_sequence_regression(model_type='reward')"]
    end

    P --- P1
    V --- V1
    R --- R1
```
Sources: [openrlhf/models/actor.py:54-94](), [openrlhf/models/model.py:21-82](), [openrlhf/trainer/ppo_utils/experience_maker.py:182]()

---

## 5. VLM and Performance Concepts

### Multimodal Training Inputs (`mm_train_inputs`)
A dictionary of tensors (e.g., `pixel_values`, `image_grid_thw`) extracted by a VLM processor. These are passed through the distributed pipeline alongside token IDs for vision-language models like Qwen3.5 [openrlhf/utils/vlm_utils.py:106-117]().

### ZeRO-3 Leaf Modules
A mechanism to handle hybrid architectures or MoE (Mixture of Experts) models where standard DeepSpeed ZeRO-3 prefetching fails due to dynamic routing. It forces whole-module allgather for specific layers [openrlhf/models/utils.py:10-33]().

*   **SparseMoeBlock**: Automatically detected as a ZeRO-3 leaf to handle dynamic expert routing [openrlhf/models/utils.py:42-44]().
*   **_patch_zero3_weight_mapping**: A patch applied to `transformers.integrations.deepspeed` to correctly handle weight mapping for ZeRO-3 when loading models, especially with LoRA [openrlhf/models/actor.py:16-51]().

### Log Probabilities from Logits
Efficient computation of log probabilities, utilizing `flash_attn` triton kernels (specifically `cross_entropy_loss`) when available for `float32` dtypes to reduce peak memory [openrlhf/models/utils.py:139-151]().

### KL Estimator
A method for approximating the KL divergence between two probability distributions, used in RL algorithms like PPO to penalize large policy shifts.
*   **k1**: A direct approximation of KL divergence, `log_ratio` [openrlhf/models/utils.py:96]().
*   **k2**: A non-negative KL approximation, `log_ratio**2 / 2.0` [openrlhf/models/utils.py:98-100]().
*   **k3**: Another non-negative KL approximation, `(-k3_log_ratio).exp() - 1 + k3_log_ratio` [openrlhf/models/utils.py:104-109]().
*   **unbiased_gradient**: A flag that, when true, enables an importance-sampling-corrected reverse-KL gradient for `compute_approx_kl`, ensuring a more accurate gradient flow for off-policy updates while preserving the chosen estimator's forward value [openrlhf/models/utils.py:87-91](). This is tested in `test_kl_estimator_gradient.py` [tests/test_kl_estimator_gradient.py:59-67]().

### KL Controller
Manages the KL divergence penalty coefficient.
*   **AdaptiveKLController**: Dynamically adjusts the KL coefficient to hit a target KL value [openrlhf/trainer/ppo_trainer.py:172-174]().
*   **FixedKLController**: Uses a static KL coefficient [openrlhf/trainer/ppo_trainer.py:176]().

### Loss Normalization Utilities
Specialized functions for scaling loss correctly during distributed training and gradient accumulation.
*   **aggregate_loss**: Aggregates losses across ranks [openrlhf/trainer/ray/ppo_actor.py:15]().
*   **iter_grad_accum_global_norm**: Normalizes gradients per optimizer step [openrlhf/utils/loss_utils.py:26]().

Sources: [openrlhf/utils/vlm_utils.py:106-117](), [openrlhf/models/utils.py:10-151](), [openrlhf/trainer/ppo_trainer.py:172-176](), [openrlhf/trainer/ray/ppo_actor.py:15](), [openrlhf/utils/loss_utils.py:26](), [openrlhf/models/actor.py:16-51](), [tests/test_kl_estimator_gradient.py:59-67]()