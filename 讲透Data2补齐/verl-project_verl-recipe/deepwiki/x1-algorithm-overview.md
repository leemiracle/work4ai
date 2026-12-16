<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-recipe · extra page Algorithm Overview · fetched 2026-11-22 -->

# Algorithm Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spo/README.md](spo/README.md)
- [spo/agent_loop/__init__.py](spo/agent_loop/__init__.py)
- [spo/agent_loop/spo_agent_loop.py](spo/agent_loop/spo_agent_loop.py)
- [spo/agent_loop/spo_tool_agent_loop.py](spo/agent_loop/spo_tool_agent_loop.py)
- [spo/config/spo_agent.yaml](spo/config/spo_agent.yaml)
- [spo/config/spo_trainer.yaml](spo/config/spo_trainer.yaml)
- [spo/environment.yml](spo/environment.yml)
- [spo/estimate_offline_values/eval.sh](spo/estimate_offline_values/eval.sh)
- [spo/estimate_offline_values/merge_offline_values.py](spo/estimate_offline_values/merge_offline_values.py)
- [spo/estimate_offline_values/split_dapo_into_subsets.py](spo/estimate_offline_values/split_dapo_into_subsets.py)
- [spo/spo_ray_trainer.py](spo/spo_ray_trainer.py)

</details>



## Purpose and Scope

This page explains the **Single-stream Policy Optimization (SPO)** algorithm as implemented in the `spo` recipe. SPO is an advanced policy optimization method that improves training efficiency by generating only one response per prompt instead of multiple responses, using Bayesian methods and Thompson sampling to guide exploration.

For details on the data preparation pipeline that creates offline value estimates, see [Data Preparation Pipeline](7.2.2). For implementation details of the training system, see [Training Configuration](7.2.3).

**Sources:** [spo/README.md:1-20](), [spo/spo_ray_trainer.py:17-20]()

---

## Core Concept

SPO reduces the computational cost of reinforcement learning from human feedback (RLHF) by generating a **single response per prompt** during training, in contrast to methods like GRPO (Group Relative Policy Optimization) that generate multiple responses per prompt. To compensate for the reduced sampling, SPO uses:

1. **Offline Value Estimation**: Pre-computed quality scores for responses that initialize a value function.
2. **Thompson Sampling**: Bayesian exploration strategy that selects prompts based on uncertainty.
3. **Alpha/Beta Tracking**: Maintains a Beta distribution for each prompt's expected reward.
4. **KL-based Rho Smoothing**: Discounts old samples based on policy drift.

The key insight is that by intelligently selecting which prompts to sample from, SPO can achieve similar or better performance than GRPO while using significantly fewer generations per training step.

**Sources:** [spo/README.md:68-70](), [spo/spo_ray_trainer.py:73-79]()

---

## SPO vs GRPO Comparison

### SPO vs GRPO: Training Configuration Comparison

```mermaid
graph TB
    subgraph GRPO["GRPO (Group Relative Policy Optimization)"]
        G_PROMPT["Prompt"]
        G_GEN["Generate<br/>8 responses<br/>per prompt"]
        G_BATCH["Training Batch<br/>Size: 96"]
        G_MINI["PPO Mini-batch<br/>Size: 12"]
        G_ADV["Group-based<br/>Advantage<br/>Estimation"]
        
        G_PROMPT --> G_GEN
        G_GEN --> G_BATCH
        G_BATCH --> G_MINI
        G_MINI --> G_ADV
    end
    
    subgraph SPO["SPO (Single-stream Policy Optimization)"]
        S_OFFLINE["Offline Values<br/>offline_values.json"]
        S_THOMPSON["Thompson Sampling<br/>Weighted Prompt<br/>Selection"]
        S_PROMPT["Selected Prompt"]
        S_GEN["Generate<br/>1 response<br/>per prompt"]
        S_BATCH["Training Batch<br/>Size: 768<br/>(8x larger)"]
        S_MINI["PPO Mini-batch<br/>Size: 96<br/>(8x larger)"]
        S_ADV["Bayesian<br/>Advantage:<br/>r - p_hat"]
        S_UPDATE["Alpha/Beta<br/>Update with<br/>rho smoothing"]
        
        S_OFFLINE --> S_THOMPSON
        S_THOMPSON --> S_PROMPT
        S_PROMPT --> S_GEN
        S_GEN --> S_BATCH
        S_BATCH --> S_MINI
        S_MINI --> S_ADV
        S_ADV --> S_UPDATE
        S_UPDATE -.feeds back.-> S_THOMPSON
    end
```

### Configuration Parameters

| Aspect | GRPO | SPO | Ratio |
|--------|------|-----|-------|
| Responses per prompt | 8 | 1 | 1:8 |
| Training batch size | 96 | 768 | 1:8 |
| PPO mini-batch size | 12 | 96 | 1:8 |
| Generation batch size | 96 | 14,000 | 1:146 |
| Requires offline values | No | Yes | - |
| Prompt selection | Random | Thompson Sampling | - |
| Advantage estimation | Group-relative | Bayesian (r - p_hat) | - |

The 8x increase in batch sizes for SPO compensates for generating only 1 response per prompt, maintaining similar total samples per training step. The very large generation batch size (14,000) enables efficient batched generation across multiple prompts.

**Sources:** [spo/estimate_offline_values/eval.sh:45-53](), [spo/spo_ray_trainer.py:73-79]()

---

## Thompson Sampling for Prompt Selection

### Algorithm Flow

```mermaid
graph TB
    subgraph State["Per-Prompt State"]
        ALPHA["alpha[prompt]<br/>Success count<br/>(Bayesian)"]
        BETA["beta[prompt]<br/>Failure count<br/>(Bayesian)"]
    end
    
    subgraph Sampling["Thompson Sampling Process"]
        PHAT["Calculate p_hat<br/>p_hat = alpha / (alpha + beta)"]
        WEIGHT["Calculate weight<br/>w = sqrt(p_hat * (1 - p_hat)) + ε"]
        NORMALIZE["Normalize weights<br/>to probabilities"]
        SAMPLE["Sample prompts<br/>using np.random.choice<br/>with computed probs"]
    end
    
    subgraph Training["Training Step"]
        GENERATE["Generate 1 response<br/>per sampled prompt"]
        REWARD["Compute reward r<br/>(0 or 1 for correctness)"]
        RHO["Calculate rho<br/>(KL-based discount)"]
        UPDATE["Update parameters<br/>alpha = rho*alpha + r<br/>beta = rho*beta + (1-r)"]
    end
    
    ALPHA --> PHAT
    BETA --> PHAT
    PHAT --> WEIGHT
    WEIGHT --> NORMALIZE
    NORMALIZE --> SAMPLE
    SAMPLE --> GENERATE
    GENERATE --> REWARD
    REWARD --> RHO
    RHO --> UPDATE
    UPDATE -.next iteration.-> ALPHA
    UPDATE -.next iteration.-> BETA
```

### Implementation Details

The Thompson sampling implementation selects prompts based on uncertainty in their expected rewards:

1. **Compute Expected Success Rate** (`p_hat`):
   - `p_hat = alpha / (alpha + beta)` for each prompt.
   - Represents current estimate of prompt's success probability.

2. **Calculate Exploration Weight**:
   - `weight = sqrt(p_hat * (1 - p_hat)) + EXPLORATION_EPSILON`.
   - Maximum weight occurs at `p_hat = 0.5` (maximum uncertainty).
   - `EXPLORATION_EPSILON = 0.05` ensures minimum exploration.

3. **Weighted Sampling**:
   - Normalize weights to probabilities.
   - Use `np.random.choice()` with computed probabilities.

This approach balances **exploitation** (sampling prompts with high expected reward) and **exploration** (sampling prompts with high uncertainty).

**Sources:** [spo/spo_ray_trainer.py:385-437]()

---

## Offline Value Estimation

### Role and Purpose

Offline value estimation is a crucial preprocessing step in SPO that estimates the quality of responses in your training dataset using a pretrained model. This provides:

1. **Better Initial Estimates**: Instead of starting with uniform priors, SPO begins with informed estimates.
2. **Faster Convergence**: Good initial alpha/beta values reduce exploration needed.
3. **Stable Training**: Reduces variance in early training steps.

### Integration with Alpha/Beta

The offline values are loaded from a JSON file and used to initialize the Bayesian parameters:

```mermaid
graph LR
    subgraph Preprocessing["Offline Value Estimation (Preprocessing)"]
        EVAL["Evaluate responses<br/>with pre-trained model"]
        SCORES["Compute scores<br/>for each response"]
        JSON["offline_values.json<br/>{prompt: [scores]}"]
    end
    
    subgraph Initialization["Training Initialization"]
        LOAD["Load offline_values.json"]
        NEFF["Select N_eff samples<br/>per prompt"]
        CALC["Calculate initial<br/>alpha and beta"]
        INIT["alpha = N_init * (sum + 0.5) / (N_eff + 1)<br/>beta = N_init * (N_eff - sum + 0.5) / (N_eff + 1)"]
    end
    
    subgraph Training["During Training"]
        SAMPLE["Thompson Sampling<br/>uses alpha/beta"]
        UPDATE["Update alpha/beta<br/>based on new rewards"]
    end
    
    EVAL --> SCORES
    SCORES --> JSON
    JSON --> LOAD
    LOAD --> NEFF
    NEFF --> CALC
    CALC --> INIT
    INIT --> SAMPLE
    SAMPLE --> UPDATE
    UPDATE -.next step.-> SAMPLE
```

### Initialization Formula

Given offline scores for a prompt, the initialization is:

- `N_init = 1 / (1 - rho_clip_lower)` - Effective sample count based on rho clipping.
- `alpha[prompt] = N_init * (sum(offline_scores) + 0.5) / (N_eff + 1)`
- `beta[prompt] = N_init * (N_eff - sum(offline_scores) + 0.5) / (N_eff + 1)`

Where:
- `N_eff` is the number of offline samples to use (default: 8).
- `sum(offline_scores)` counts successes (scores > 0).

**Sources:** [spo/README.md:68-70](), [spo/spo_ray_trainer.py:361-381]()

---

## Bayesian Update Framework

### Alpha and Beta Parameters

SPO maintains a **Beta distribution** for each prompt's expected reward, parameterized by `alpha` (successes) and `beta` (failures).

- The expected success rate is: `p_hat = alpha / (alpha + beta)`
- The effective sample count is: `N_eff = alpha + beta`

### Update Mechanism

```mermaid
graph TB
    subgraph BeforeUpdate["Before Update"]
        OLD_ALPHA["alpha_old"]
        OLD_BETA["beta_old"]
        RHO["rho<br/>(discount factor)"]
    end
    
    subgraph Observation["New Observation"]
        REWARD["reward r<br/>r ∈ {0, 1}"]
    end
    
    subgraph AfterUpdate["After Update"]
        NEW_ALPHA["alpha_new = rho * alpha_old + r"]
        NEW_BETA["beta_new = rho * beta_old + (1 - r)"]
        NEW_NEFF["N_eff_new = alpha_new + beta_new<br/>= rho * N_eff_old + 1"]
    end
    
    OLD_ALPHA --> NEW_ALPHA
    OLD_BETA --> NEW_BETA
    RHO --> NEW_ALPHA
    RHO --> NEW_BETA
    REWARD --> NEW_ALPHA
    REWARD --> NEW_BETA
```

### Mathematical Properties

1. **New Sample Weight**: Each new observation adds exactly 1.0 to the effective sample count.
2. **Old Sample Discount**: Previous observations are discounted by factor `rho ∈ [0, 1]`.
3. **Forgetting Rate**: When `rho < 1`, old samples exponentially decay, allowing adaptation to policy changes.

**Sources:** [spo/spo_ray_trainer.py:662-677]()

---

## KL-Based Rho Smoothing

### Motivation

The discount factor `rho` controls how much to trust old samples. When the policy changes significantly, old samples become less representative. SPO uses **KL divergence** between old and current log probabilities to measure this drift.

### Rho Calculation Types

| Type | Formula | Use Case |
|------|---------|----------|
| `constant` | `rho = fixed_value` | Debugging, baseline comparison. |
| `kl` | `rho = 2^(-D / D_half)` | Adaptive discounting based on policy drift. |

Where `D_half = 0.06` is the half-life parameter.

### KL-Based Rho Flow

```mermaid
graph TB
    subgraph PastData["Past Generated Data"]
        PAST_PROTO["past_dataprotos<br/>(from prompt2protodata)"]
        PAST_LOG["past_log_probs<br/>(from prompt2log_probs)"]
    end
    
    subgraph CurrentPolicy["Current Policy"]
        COMPUTE["actor_rollout_wg<br/>.compute_log_prob()"]
        CURR_LOG["current_log_probs"]
    end
    
    subgraph KLCalculation["KL Calculation"]
        DIFF["kl = |old_log_probs - cur_log_probs|"]
        MASK["Apply response_mask"]
        D["D = masked_mean(kl)<br/>(mean per sample)"]
    end
    
    subgraph RhoCalculation["Rho Calculation"]
        D_HALF["D_half = 0.06"]
        RHO_CALC["rho = 2^(-D / D_half)"]
        CLIP["rho_clipped = clamp(rho,<br/>min=clip_lower,<br/>max=0.96)"]
    end
    
    PAST_PROTO --> COMPUTE
    COMPUTE --> CURR_LOG
    PAST_LOG --> DIFF
    CURR_LOG --> DIFF
    DIFF --> MASK
    MASK --> D
    D --> RHO_CALC
    D_HALF --> RHO_CALC
    RHO_CALC --> CLIP
```

**Sources:** [spo/spo_ray_trainer.py:241-306]()

---

## Advantage Calculation

### SPO Advantage Formula

SPO computes advantages using the Bayesian framework: **Advantage = r - p_hat**.

### Advantage Computation Flow

```mermaid
graph TB
    subgraph Inputs["Inputs"]
        REWARD["reward tensor r<br/>(sum over tokens)"]
        ALPHA["alpha[prompt]"]
        BETA["beta[prompt]"]
    end
    
    subgraph Calculation["Advantage Calculation"]
        NEFF["N_eff = alpha + beta"]
        PHAT["p_hat = alpha / N_eff"]
        RAW_ADV["raw_adv = r - p_hat"]
        NORM["Normalize:<br/>adv = (raw_adv - mean) / (std + 1e-8)"]
        EXPAND["Expand to token-level:<br/>adv = adv.unsqueeze(-1) * response_mask"]
    end
    
    subgraph Output["Output"]
        BATCH_ADV["batch['advantages']<br/>(token-level)"]
        BATCH_RET["batch['returns']<br/>(same as advantages)"]
    end
    
    REWARD --> RAW_ADV
    ALPHA --> NEFF
    BETA --> NEFF
    NEFF --> PHAT
    PHAT --> RAW_ADV
    RAW_ADV --> NORM
    NORM --> EXPAND
    EXPAND --> BATCH_ADV
    EXPAND --> BATCH_RET
```

**Sources:** [spo/spo_ray_trainer.py:534-566]()

---

## Complete Training Loop Integration

### End-to-End SPO Training Flow

```mermaid
graph TB
    subgraph Init["Initialization (Once)"]
        LOAD_OFF["Load offline_values.json"]
        INIT_AB["Initialize alpha/beta<br/>from offline values"]
        INIT_DICT["Initialize empty dicts:<br/>prompt2protodata<br/>prompt2log_probs<br/>prompt2D"]
    end
    
    subgraph StepN["Training Step N"]
        THOMPSON["Thompson Sampling:<br/>Select prompts<br/>based on uncertainty"]
        GENERATE["Generate 1 response<br/>per selected prompt"]
        REWARD["Compute reward r"]
        LOGPROB["Compute log_probs<br/>for generated responses"]
        ADV["Calculate advantages:<br/>adv = r - p_hat"]
        UPDATE_POLICY["Update policy<br/>using PPO"]
        RHO["Calculate rho<br/>from KL divergence"]
        UPDATE_AB["Update alpha/beta:<br/>alpha = rho*alpha + r<br/>beta = rho*beta + (1-r)"]
        STORE["Store proto/log_probs<br/>for future rho calc"]
    end
    
    LOAD_OFF --> INIT_AB
    INIT_AB --> INIT_DICT
    INIT_DICT --> THOMPSON
    
    THOMPSON --> GENERATE
    GENERATE --> REWARD
    REWARD --> LOGPROB
    LOGPROB --> ADV
    ADV --> UPDATE_POLICY
    UPDATE_POLICY --> RHO
    RHO --> UPDATE_AB
    UPDATE_AB --> STORE
    STORE -.next step.-> THOMPSON
```

### Key Classes and Functions

| Component | Location | Purpose |
|-----------|----------|---------|
| `RayPPOTrainer` | [spo/spo_ray_trainer.py:72-79]() | Main SPO trainer class, extends base PPO trainer. |
| `fit()` | [spo/spo_ray_trainer.py:308-309]() | Main training loop entry point. |
| `_get_spo_rho()` | [spo/spo_ray_trainer.py:241-242]() | Calculates rho discount factor from KL divergence. |
| `SPOAgentLoopWorker` | [spo/agent_loop/spo_agent_loop.py:118-119]() | Ray remote actor for distributed execution. |

**Sources:** [spo/spo_ray_trainer.py:72-79](), [spo/spo_ray_trainer.py:241-306](), [spo/agent_loop/spo_agent_loop.py:118-125]()

---

