<!-- source: DeepWiki mcp.deepwiki.com · repo google/tunix · extra page GRPO and PPO Learners · fetched 2026-11-28 -->

# GRPO and PPO Learners

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/rl/grpo/grpo_learner_test.py](tests/rl/grpo/grpo_learner_test.py)
- [tests/rl/ppo/ppo_helpers_test.py](tests/rl/ppo/ppo_helpers_test.py)
- [tests/rl/ppo/ppo_learner_test.py](tests/rl/ppo/ppo_learner_test.py)
- [tests/rl/rl_cluster_test.py](tests/rl/rl_cluster_test.py)
- [tests/rl/rl_learner_test.py](tests/rl/rl_learner_test.py)
- [tests/rl/rl_utils_test.py](tests/rl/rl_utils_test.py)
- [tunix/rl/grpo/grpo_learner.py](tunix/rl/grpo/grpo_learner.py)
- [tunix/rl/ppo/ppo_learner.py](tunix/rl/ppo/ppo_learner.py)
- [tunix/rl/rl_cluster.py](tunix/rl/rl_cluster.py)
- [tunix/rl/rl_learner.py](tunix/rl/rl_learner.py)
- [tunix/rl/utils.py](tunix/rl/utils.py)

</details>



This page documents the reinforcement learning (RL) learner implementations in Tunix: **GRPO (Group Relative Policy Optimization)** and **PPO (Proximal Policy Optimization)**. It covers their algorithmic formulations, configuration dataclasses (`GRPOConfig` and `PPOConfig`), advantage estimation methods, loss functions, and integration with the base `RLLearner` and `RLEngine` orchestration stack.

---

## 1. Common RL Foundation and Abstraction Architecture

Both GRPO and PPO learners inherit from the abstract base class `RLLearner` (`[tunix/rl/rl_learner.py:54-56]()`) and interact with the distributed RL cluster managed by `RLEngine` (`[tunix/rl/rl_cluster.py:73-75]()`). 

The system separates training compute (actor and critic trainers), reference models, reward models, and rollout generation workers. The mapping between natural language architectural concepts and codebase code entities is illustrated below.

### Diagram: System Concepts to Code Entities

```mermaid
flowchart TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        ActorModel["Actor Policy Model"]
        ReferenceModel["Reference Policy Model"]
        ValueModel["Critic Value Model"]
        RewardSystem["Reward Manager & Functions"]
        RolloutEngine["Rollout Worker / Inference Engine"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        TrainActor["RLEngine.train_actor<br/>[tunix/rl/rl_cluster.py:94]"]
        RefModel["RLEngine.reference<br/>[tunix/rl/rl_cluster.py:124]"]
        CriticModel["RLEngine.critic<br/>[tunix/rl/rl_cluster.py:134]"]
        RewardMgr["reward_manager.py<br/>[tunix/rl/rl_learner.py:88]"]
        RolloutWorker["RLEngine.rollout_actor<br/>[tunix/rl/rl_cluster.py:107]"]
    end

    ActorModel --> TrainActor
    ReferenceModel --> RefModel
    ValueModel --> CriticModel
    RewardSystem --> RewardMgr
    RolloutEngine --> RolloutWorker
```
Sources: `[tunix/rl/rl_cluster.py:73-144]()`, `[tunix/rl/rl_learner.py:54-95]()`

---

## 2. Group Relative Policy Optimization (GRPO)

`GRPOLearner` (`[tunix/rl/grpo/grpo_learner.py:133-143]`) is a memory-efficient RL algorithm that eliminates the separate value function model required by PPO. It generates multiple responses per prompt and computes relative advantages across the group.

### Configuration (`GRPOConfig`)

The `GRPOConfig` class (`[tunix/rl/grpo/grpo_learner.py:47-110]()`) defines hyperparameters for group sampling, loss calculation, and KL divergence penalties.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `num_generations` | `int` | `2` | Number of completions generated per prompt ($G$). Must be $> 1$. |
| `num_iterations` | `int` | `1` | Number of inner optimization epochs per rollout batch ($\mu$). |
| `beta` | `float` | `0.04` | KL divergence penalty coefficient ($\beta$). Set to `0.0` to disable. |
| `epsilon` | `float` | `0.2` | Clipping parameter ($\epsilon$) for the surrogate loss. |
| `loss_algo` | `str` | `"grpo"` | Loss aggregation algorithm: `"grpo"` or `"gspo-token"`. |
| `use_rollout_logps` | `bool` | `True` | Whether to reuse rollout-side log probabilities as old-policy logps. |

Sources: `[tunix/rl/grpo/grpo_learner.py:47-110]()`

### Advantage Estimation and Loss Function

GRPO computes group-relative advantages without a critic. For a prompt with $G$ generations, given rewards $r_1, \dots, r_G$, the advantage for response $i$ is standardized within the group:

$$\hat{A}_i = \frac{r_i - \text{mean}(\mathbf{r})}{\text{std}(\mathbf{r}) + \epsilon}$$

The objective combines clipped policy loss with a reference KL penalty (`grpo_loss_fn` in `[tunix/rl/grpo/grpo_learner.py:369-461]()`):

$$\mathcal{L}_{\text{GRPO}} = -\frac{1}{N} \sum_{i=1}^{N} \min\left(r_i(\theta)\hat{A}_i, \text{clip}(r_i(\theta), 1-\epsilon, 1+\epsilon)\hat{A}_i\right) + \beta D_{\text{KL}}(\pi_\theta || \pi_{\text{ref}})$$

### Diagram: GRPO Execution & Loss Flow

```mermaid
flowchart TB
    subgraph PromptGeneration["Generation Phase"]
        PromptIn["training_input<br/>[tunix/rl/rl_learner.py:165]"] --> Gen["rl_engine.generate()<br/>[tunix/rl/grpo/grpo_learner.py:228]"]
        Gen --> Completions["Completions & Prompts"]
    end

    subgraph RewardAndAdvantage["Advantage Calculation"]
        Completions --> Rew["_compute_rewards()<br/>[tunix/rl/rl_learner.py:186]"]
        Rew --> GroupStd["Compute Group Mean & Std<br/>[tunix/rl/grpo/grpo_learner.py]"]
        GroupStd --> Adv["Advantages Âi"]
    end

    subgraph PolicyUpdate["Actor Optimization"]
        Adv --> LossFn["grpo_loss_fn<br/>[tunix/rl/grpo/grpo_learner.py:369]"]
        RefLogps["ref_per_token_logps"] --> LossFn
        OldLogps["old_per_token_logps"] --> LossFn
        LossFn --> Clip["Clipped Surrogate Ratio"]
        Clip --> Backward["actor_trainer.train()<br/>[tunix/rl/rl_cluster.py]"]
    end
```
Sources: `[tunix/rl/grpo/grpo_learner.py:166-461]()`

---

## 3. Proximal Policy Optimization (PPO)

`PPOLearner` (`[tunix/rl/ppo/ppo_learner.py:118-131]()`) implements the classic actor-critic architecture. It uses a separate value network (`critic`) to estimate state-value functions and computes advantages using Generalized Advantage Estimation (GAE).

### Configuration (`PPOConfig`)

The `PPOConfig` dataclass (`[tunix/rl/ppo/ppo_learner.py:49-117]()`) controls PPO-specific parameters including value loss coefficients, GAE lambda, and entropy regularization.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `advantage_estimator` | `str` | `"gae"` | Advantage estimation algorithm (default: Generalized Advantage Estimation). |
| `gamma` | `float` | `1.0` | Discount factor for future rewards in GAE. |
| `gae_lambda` | `float` | `0.95` | GAE trade-off parameter ($\lambda$). |
| `clip_range_value` | `float` | `0.2` | Clipping threshold for value function loss. |
| `kl_method` | `str` | `"low_var_kl"` | KL divergence estimation method (`"kl"`, `"mse_kl"`, `"low_var_kl"`). |
| `entropy_coef` | `float \| None` | `None` | Entropy regularization coefficient. |

Sources: `[tunix/rl/ppo/ppo_learner.py:49-117]()`

### Generalized Advantage Estimation (GAE)

PPO relies on value predictions from the critic model to compute Temporal Difference (TD) residuals and GAE advantages. The implementation resides in `compute_gae_advantages` (`[tunix/rl/algo_core.py]`):

$$\delta_t^V = r_t + \gamma V(s_{t+1}) - V(s_t)$$

$$\hat{A}_t^{\text{GAE}(\gamma, \lambda)} = \sum_{l=0}^{T-t-1} (\gamma \lambda)^l \delta_{t+l}^V$$

The returns are defined as $\hat{R}_t = \hat{A}_t + V(s_t)$.

### Diagram: PPO Actor-Critic and GAE Data Flow

```mermaid
flowchart TB
    subgraph RolloutStage["Rollout & Value Estimation"]
        Input["Prompts"] --> ActorGen["Actor Model<br/>Generate Completions"]
        ActorGen --> CriticEval["Critic Model<br/>Estimate Values V(s)<br/>[tunix/rl/utils.py:150]"]
    end

    subgraph AdvantageStage["GAE Computation"]
        CriticEval --> TD["Compute TD Residuals δ"]
        TD --> GAE["compute_gae_advantages()<br/>[tunix/rl/algo_core.py]"]
        GAE --> Whitening["Masked Whitening<br/>[tunix/rl/algo_core.py]"]
    end

    subgraph DualOptimization["PPO Optimization"]
        Whitening --> PolicyLoss["Actor Policy Loss<br/>Clipped Surrogate Objective"]
        Whitening --> ValueLoss["Critic Value Loss<br/>Clipped Value Objective"]
        PolicyLoss --> ActorUpdate["Update Actor Weights"]
        ValueLoss --> CriticUpdate["Update Critic Weights"]
    end
```
Sources: `[tunix/rl/ppo/ppo_learner.py:118-172]`, `[tunix/rl/algo_core.py]()`

---

## 4. Training Loop Orchestration & Micro-Batching

Both learners inherit the training lifecycle from `RLLearner` (`[tunix/rl/rl_learner.py:54]()`). They manage micro-batching across rollout generation, log-probability computation, and gradient accumulation.

### Micro-Batching Parameters

To prevent out-of-memory (OOM) errors on large sequence lengths, Tunix decouples batch sizes into three distinct configurations (`[tunix/rl/rl_cluster.py:102-112]()`):

1. **`rollout_micro_batch_size`**: Controls batch sizes sent to the sampler during rollout generation.
2. **`compute_logps_micro_batch_size`**: Controls batch chunking when recomputing reference or old policy log probabilities.
3. **`train_micro_batch_size`**: Controls gradient accumulation micro-batches during trainer updates.

Micro-batches are merged using `utils.merge_micro_batches` (`[tunix/rl/utils.py:175-204]()`) when assembling training tensors.

Sources: `[tunix/rl/rl_learner.py:156-161]()`, `[tunix/rl/utils.py:175-204]()`

---

