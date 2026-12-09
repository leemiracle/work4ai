<!-- source: DeepWiki mcp.deepwiki.com · repo google/tunix · extra page Advanced RL Algorithms · fetched 2026-11-28 -->

# Advanced RL Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/rl/algorithm_config_test.py](tests/rl/algorithm_config_test.py)
- [tests/rl/function_registry_test.py](tests/rl/function_registry_test.py)
- [tests/rl/grpo/dapo_learner_test.py](tests/rl/grpo/dapo_learner_test.py)
- [tests/rl/grpo/drgrpo_learner_test.py](tests/rl/grpo/drgrpo_learner_test.py)
- [tunix/rl/algo_core.py](tunix/rl/algo_core.py)
- [tunix/rl/algorithm_config.py](tunix/rl/algorithm_config.py)
- [tunix/rl/function_registry.py](tunix/rl/function_registry.py)
- [tunix/rl/grpo/dapo_learner.py](tunix/rl/grpo/dapo_learner.py)
- [tunix/rl/grpo/drgrpo_learner.py](tunix/rl/grpo/drgrpo_learner.py)

</details>



This page documents specialized reinforcement learning (RL) variants and extensions implemented in Tunix, including GSPO-Token, DAPO (Decoupled Advantage Policy Optimization), Dr.GRPO, core algorithmic utilities in `algo_core`, and the thread-safe `FunctionRegistry` system. These advanced techniques provide token-level optimization, robust handling of negative advantages, overlong penalty shaping, and clean extensibility.

For core GRPO and PPO implementations, see [GRPO and PPO Learners](#4.2.2). For the base RL training infrastructure and orchestration, see [RLLearner Base and Training Orchestration](#4.2.4).

Sources: `[tunix/rl/algorithm_config.py:1-41]()`, `[tunix/rl/algo_core.py:1-42]()`

---

## Overview and Configuration System

Tunix configures RL variants via `AlgorithmConfig` and its specialized child classes (such as `DrGRPOConfig` and `DAPOConfig`), which validate allowed algorithm variants, advantage estimators, and policy loss functions upon initialization `[tunix/rl/algorithm_config.py:18-75]()`.

```mermaid
graph TB
    subgraph "Natural Language Space"
        ConfigDesc["Algorithm Configuration"]
        AlgoVariant["Algorithm Variant Selector"]
        AdvEstimator["Advantage Estimator"]
        LossFn["Policy Loss Function"]
    end
    
    subgraph "Code Entity Space"
        AlgConfig["AlgorithmConfig<br/>(algorithm_config.py:19)"]
        DrConfig["DrGRPOConfig<br/>(drgrpo_learner.py:29)"]
        DapoConfig["DAPOConfig<br/>(dapo_learner.py:28)"]
        PostInit["AlgorithmConfig.__post_init__<br/>(algorithm_config.py:42)"]
    end
    
    ConfigDesc --> AlgConfig
    AlgoVariant --> AlgConfig
    AdvEstimator --> AlgConfig
    LossFn --> AlgConfig
    AlgConfig --> PostInit
    AlgConfig --> DrConfig
    AlgConfig --> DapoConfig
```

**Sources:** `[tunix/rl/algorithm_config.py:18-75]()`, `[tunix/rl/grpo/drgrpo_learner.py:28-36]()`, `[tunix/rl/grpo/dapo_learner.py:28-74]()`

---

## Core Algorithm Utilities (`algo_core`)

The `tunix/rl/algo_core.py` module provides foundational JAX-jit compiled functions for advantage estimation, masking, whitening, and policy loss calculation `[tunix/rl/algo_core.py:15-220]()`.

### Generalized Advantage Estimation (GAE)
`compute_gae_advantages` calculates temporal difference residuals (`δ_t`) and recursive GAE advantages (`A_t`) across rollout steps `[tunix/rl/algo_core.py:33-114]()`:

```
δ_t = r_t + γ * V(s_{t+1}) - V(s_t)
A_t = δ_t + (γ * λ) * A_{t+1}
```

It relies on helper routines like `masked_whiten`, `masked_mean`, and `masked_var` to ensure padding tokens are excluded from normalization statistics `[tunix/rl/algo_core.py:117-159]()`.

```mermaid
graph LR
    subgraph "Natural Language Space"
        RawRewards["Rewards & Values"]
        Mask["Completion Mask"]
        NormalizedAdv["Whitened Advantages"]
    end
    
    subgraph "Code Entity Space"
        GAE["compute_gae_advantages<br/>(algo_core.py:35)"]
        Scan["jax.lax.scan<br/>(algo_core.py:98)"]
        Whiten["masked_whiten<br/>(algo_core.py:117)"]
        MeanVar["masked_mean / masked_var<br/>(algo_core.py:133-144)"]
    end
    
    RawRewards --> GAE
    Mask --> GAE
    GAE --> Scan
    Scan --> Whiten
    Whiten --> MeanVar
    MeanVar --> NormalizedAdv
```

**Sources:** `[tunix/rl/algo_core.py:33-159]()`

---

## Dr.GRPO: Decoupled Relative Policy Optimization

Dr. GRPO introduces modifications to standard GRPO by omitting the standard deviation scaling factor in advantage calculation and employing a specific loss aggregation mode `[tunix/rl/grpo/drgrpo_learner.py:28-39]()`.

### Implementation and Configuration

`DrGRPOConfig` inherits from `GRPOConfig`, setting `algo_variant="drgrpo"`, `advantage_estimator="drgrpo"`, and `loss_agg_mode="sequence-mean-token-scale"` `[tunix/rl/grpo/drgrpo_learner.py:28-36]()`. The corresponding learner `DrGRPOLearner` wraps `GrpoLearner` `[tunix/rl/grpo/drgrpo_learner.py:38-39]()`.

```mermaid
graph TB
    subgraph "Natural Language Space"
        DrGrpoDesc["Dr. GRPO Configuration"]
        AdvCalc["Advantage without Std Scaling"]
    end
    
    subgraph "Code Entity Space"
        ConfigClass["DrGRPOConfig<br/>(drgrpo_learner.py:29)"]
        ParentConfig["grpo_learner_lib.GRPOConfig<br/>(grpo_learner.py)"]
        LearnerClass["DrGRPOLearner<br/>(drgrpo_learner.py:38)"]
        AdvCompute["algo_core.compute_drgrpo_advantages<br/>(algo_core.py:143)"]
    end
    
    DrGrpoDesc --> ConfigClass
    ConfigClass --> ParentConfig
    ConfigClass --> LearnerClass
    AdvCalc --> AdvCompute
```

**Sources:** `[tunix/rl/grpo/drgrpo_learner.py:28-40]`, `[tests/rl/grpo/drgrpo_learner_test.py:73-148]()`

---

## DAPO: Decoupled Advantage Policy Optimization

DAPO builds on GRPO by utilizing dynamic sampling, higher clipping bounds (`epsilon_high`), no KL penalty (`beta=None`), token-level loss aggregation (`loss_agg_mode="token-mean"`), and built-in overlong buffer reward shaping `[tunix/rl/grpo/dapo_learner.py:28-74]()`.

### DAPO Configuration and Reward Shaping

`DAPOConfig` validates configuration constraints such as `epsilon_high >= epsilon` and requires valid overlong buffer parameters if enabled `[tunix/rl/grpo/dapo_learner.py:76-104]()`. The `reward_shaping` function computes negative penalties for responses exceeding expected length thresholds `[tunix/rl/grpo/dapo_learner.py:106-132]()`.

```mermaid
graph TB
    subgraph "Natural Language Space"
        DapoConfig["DAPO Configuration"]
        OverlongShaping["Overlong Reward Shaping"]
        Learner["DAPOLearner Initialization"]
    end
    
    subgraph "Code Entity Space"
        ConfigDef["DAPOConfig<br/>(dapo_learner.py:28)"]
        PostInit["DAPOConfig.__post_init__<br/>(dapo_learner.py:76)"]
        ShapingFn["reward_shaping<br/>(dapo_learner.py:106)"]
        LearnerClass["DAPOLearner<br/>(dapo_learner.py:134)"]
    end
    
    DapoConfig --> ConfigDef
    ConfigDef --> PostInit
    OverlongShaping --> ShapingFn
    Learner --> LearnerClass
    LearnerClass --> ShapingFn
```

**Sources:** `[tunix/rl/grpo/dapo_learner.py:28-159]`, `[tests/rl/grpo/dapo_learner_test.py:68-199]()`

---

## GSPO-Token: Token-Level Group Sampling

GSPO-Token (Group-wise Sampling Policy Optimization at Token level) extends GRPO by computing importance sampling ratios at the token level rather than sequence level `[tunix/rl/grpo/grpo_learner.py:469-479]()`.

### Key Computation Steps

1. **Sequence-level aggregation**: Average token-level log probabilities over the completion mask.
2. **Gradient detachment**: Stop gradients on current log probs and reattach sequence-level ratio.
3. **Clipping**: Limit importance ratios to a maximum of 10.0 to prevent instability.

```python
grpo_config = GRPOConfig(
    num_generations=2,
    num_iterations=1,
    loss_algo="gspo-token",
    epsilon=0.2,
    beta=0.04
)
```

**Sources:** `[tunix/rl/grpo/grpo_learner.py:79-84]`, `[tunix/rl/grpo/grpo_learner.py:469-479]()`

---

## Dual-Clip PPO & Entropy Regularization

Dual-Clip PPO adds a second clipping bound `ε_c > 1` specifically applied to negative advantages to prevent over-penalizing policies when the value function overestimates returns `[tunix/rl/ppo/ppo_learner.py:543]()`. Entropy regularization adds an entropy bonus term (`entropy_coef`) to encourage exploration `[tunix/rl/ppo/ppo_learner.py:543]()`.

### PPO Extension Matrix

| Feature | Parameter | Default | Valid Range | Logged Metrics |
|---------|-----------|---------|-------------|----------------|
| Dual-Clip | `epsilon_c` | `None` | `> 1.0` | `pg_clipfrac_lower` |
| Entropy Reg | `entropy_coef` | `None` | `≥ 0.0` | `loss/entropy` |
| Asym Clip | `epsilon_low/high` | `epsilon` | `> 0.0` | — |

**Sources:** `[tunix/rl/ppo/ppo_learner.py:46-112]`, `[tunix/rl/ppo/ppo_learner.py:543]()`

---

## Function and Algorithm Registries

Tunix uses `FunctionRegistry` (`tunix/rl/function_registry.py`) to manage thread-safe registrations for policy loss functions, value loss functions, advantage estimators, and reward managers `[tunix/rl/function_registry.py:26-120]()`.

### Registry Architecture

```mermaid
graph TB
    subgraph "Natural Language Space"
        CustomLoss["Custom Loss Registration"]
        CustomAdv["Custom Advantage Estimator"]
        Lookup["Registry Lookup"]
    end
    
    subgraph "Code Entity Space"
        RegistryClass["FunctionRegistry<br/>(function_registry.py:26)"]
        DefaultRegistry["default_registry<br/>(function_registry.py:120)"]
        RegisterFn["FunctionRegistry.register<br/>(function_registry.py:68)"]
        GetFn["FunctionRegistry.get<br/>(function_registry.py:91)"]
    end
    
    CustomLoss --> RegistryClass
    CustomAdv --> RegistryClass
    RegistryClass --> DefaultRegistry
    RegisterFn --> DefaultRegistry
    Lookup --> GetFn
    GetFn --> DefaultRegistry
```

### Registering Custom Functions

```python
from tunix.rl import function_registry

@function_registry.register_policy_loss_fn("my_custom_loss")
def my_custom_loss_fn(model, train_example, algo_config, pad_id, eos_id):
    ...
    return loss, {"custom_metric": value}
```

**Sources:** `[tunix/rl/function_registry.py:26-169]`, `[tests/rl/function_registry_test.py:31-125]()`

---

