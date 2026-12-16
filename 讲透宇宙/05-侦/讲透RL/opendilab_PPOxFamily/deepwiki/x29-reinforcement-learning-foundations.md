<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/PPOxFamily · extra page Reinforcement Learning Foundations · fetched 2026-12-07 -->

# Reinforcement Learning Foundations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter1_overview/a2c.py](chapter1_overview/a2c.py)
- [chapter1_overview/chapter1_homework.pdf](chapter1_overview/chapter1_homework.pdf)
- [chapter1_overview/chapter1_qa.pdf](chapter1_overview/chapter1_qa.pdf)
- [chapter1_overview/pg.py](chapter1_overview/pg.py)
- [chapter1_overview/ppo.py](chapter1_overview/ppo.py)

</details>



## Purpose and Scope

This document explains the core reinforcement learning algorithms that form the foundation of the PPOxFamily. We cover the progression from basic Policy Gradient (PG) methods to Advantage Actor-Critic (A2C) and finally to Proximal Policy Optimization (PPO). Understanding these fundamental algorithms is essential for grasping the more advanced techniques covered in later sections of this course. For specific implementations building on these foundations, see [Action Spaces](#3) and [Optimization Tricks](#8).

## Core Reinforcement Learning Framework

Reinforcement learning (RL) involves an agent learning to make decisions by interacting with an environment to maximize cumulative reward. Before diving into specific algorithms, it's important to understand the basic RL framework:

```mermaid
flowchart LR
    Agent["Agent (Policy π)"] --> |"Action (a_t)"|Environment
    Environment --> |"State (s_t)"|Agent
    Environment --> |"Reward (r_t)"|Agent
    Agent --> |"Update"|Agent
```

Title: Basic Reinforcement Learning Loop

Sources: [chapter1_overview/pg.py:1-10](), [chapter1_overview/a2c.py:1-12](), [chapter1_overview/ppo.py:1-10]()

The core components involved in this process are:

| Component | Description |
|-----------|-------------|
| Agent | Entity that makes decisions based on a policy π(a\|s) |
| Environment | External system with which the agent interacts |
| State (s) | Representation of the environment at a given time |
| Action (a) | Decision made by the agent based on the state |
| Reward (r) | Feedback signal indicating the quality of an action |
| Return (G) | Cumulative sum of rewards, often discounted |

In the following sections, we'll explore increasingly sophisticated algorithms for optimizing the agent's policy.

## Policy Gradient (PG)

### Concept and Objective

Policy Gradient (also known as REINFORCE) is one of the simplest and most fundamental policy-based RL algorithms. It directly optimizes the policy parameters to maximize expected returns.

The objective function for Policy Gradient is:

$$- \frac{1}{N} \sum_{n=1}^{N} \log(\pi(a^n|s^n)) G_t^n$$

Where:
- π(a|s) is the policy (probability of taking action a in state s)
- G_t is the return (cumulative reward) from timestep t onwards
- N is the batch size

```mermaid
flowchart TD
    subgraph "pg_error Function"
        input["Input: logit, action, return_"]
        dist["Create distribution from logits"]
        logprob["Calculate log_prob of actions"]
        policy_loss["Policy loss = -(log_prob * return_).mean()"]
        entropy["Entropy bonus = dist.entropy().mean()"]
        output["Output: policy_loss, entropy_loss"]
    end
    
    input --> dist
    dist --> logprob
    logprob --> policy_loss
    dist --> entropy
    policy_loss --> output
    entropy --> output
```

Title: Policy Gradient Implementation Flow

Sources: [chapter1_overview/pg.py:18-34]()

### Implementation

The implementation in `pg.py` consists of:

1. The `pg_data` namedtuple for organizing input data
2. The `pg_error` function that computes the policy gradient loss

The core implementation creates a categorical distribution from logits, calculates the log probability of the chosen actions, and computes the policy loss by multiplying these log probabilities by the returns. An entropy bonus is also included to encourage exploration.

```python
# Policy loss: $$- \frac 1 N \sum_{n=1}^{N} log(\pi(a^n|s^n)) G_t^n$$
policy_loss = -(log_prob * return_).mean()

# Entropy bonus: $$\frac 1 N \sum_{n=1}^{N} \sum_{a^n}\pi(a^n|s^n) log(\pi(a^n|s^n))$$
entropy_loss = dist.entropy().mean()
```

Sources: [chapter1_overview/pg.py:28-32]()

### Limitations

While conceptually simple, Policy Gradient methods often suffer from high variance in gradient estimation. This can lead to unstable training and slow convergence. This limitation motivates the development of more advanced methods like A2C and PPO.

## Advantage Actor-Critic (A2C)

### Concept and Objective

A2C addresses the high variance issue of Policy Gradient by introducing a baseline function, typically implemented as a value function. This creates an "advantage" function that indicates how much better an action is compared to the average action in a given state.

The objective function for A2C is:

$$- \frac{1}{N} \sum_{n=1}^{N} \log(\pi(a^n|s^n)) A^{\pi}(s^n, a^n)$$

Where:
- A^π(s,a) is the advantage function, often estimated as: A(s,a) = Q(s,a) - V(s)
- V(s) is the value function estimating the expected return from state s
- Q(s,a) is the action-value function estimating the expected return after taking action a in state s

```mermaid
flowchart LR
    subgraph "Actor-Critic Architecture"
        subgraph "Actor (Policy Network)"
            state1["State (s)"] --> policy["Policy π(a|s)"]
            policy --> action["Action (a)"]
        end
        
        subgraph "Critic (Value Network)"
            state2["State (s)"] --> value["Value V(s)"]
            value --> advantage["Advantage A(s,a)"]
        end
        
        action --> Environment["Environment"]
        Environment --> reward["Reward (r)"]
        Environment --> next_state["Next State (s')"]
        
        advantage --> policy_update["Policy Update"]
        reward --> value_update["Value Update"]
    end
```

Title: Actor-Critic Architecture

Sources: [chapter1_overview/a2c.py:1-12](), [chapter1_overview/a2c.py:21-42]()

### Implementation

The A2C implementation in `a2c.py` builds on the Policy Gradient approach by adding a value function and advantage estimation:

1. The `a2c_data` namedtuple includes additional fields for value and advantage
2. The `a2c_error` function computes both policy loss and value loss

The key components include:

```python
# Policy loss: $$- \frac 1 N \sum_{n=1}^{N} log(\pi(a^n|s^n)) A^{\pi}(s^n, a^n)$$
policy_loss = -(logp * adv * weight).mean()

# Value loss: $$\frac 1 N \sum_{n=1}^{N} (G_t^n - V(s^n))^2$$
value_loss = (F.mse_loss(return_, value, reduction='none') * weight).mean()

# Entropy bonus: $$\frac 1 N \sum_{n=1}^{N} \sum_{a^n}\pi(a^n|s^n) log(\pi(a^n|s^n))$$
entropy_loss = (dist.entropy() * weight).mean()
```

Sources: [chapter1_overview/a2c.py:35-40]()

### Advantages over PG

A2C offers several improvements over basic Policy Gradient:
1. Reduced variance in gradient estimation through the advantage function
2. More stable and efficient learning by leveraging a critic (value function)
3. Support for both on-policy and off-policy learning
4. Can incorporate importance sampling for off-policy data

## Proximal Policy Optimization (PPO)

### Concept and Objective

PPO builds on A2C by introducing a constraint on policy updates to prevent excessive policy changes. This is achieved through a clipped objective function that discourages large policy updates.

The objective function for PPO is:

$$\min(\frac{\pi_{\theta}(a_{t}|s_{t})}{\pi_{\theta_k}(a_{t}|s_{t})}A^{\theta_k}(s_{t},a_{t}),\text{clip}(\frac{\pi_{\theta}(a_{t}|s_{t})}{\pi_{\theta_k}(a_{t}|s_{t})}, 1-\epsilon,1+\epsilon)A^{\theta_k}(s_{t},a_{t}))$$

Where:
- π_θ is the current policy
- π_θk is the old policy (before update)
- ε is the clip ratio (typically 0.1 or 0.2)
- A^θk is the advantage function estimated under the old policy

```mermaid
flowchart TD
    subgraph "PPO Algorithm Flow"
        collect["Collect trajectories using current policy"]
        compute_adv["Compute advantages"]
        for_epoch["For each epoch:"]
        for_batch["For each mini-batch:"]
        compute_ratio["Compute probability ratio r(θ)"]
        clip_ratio["Clip ratio: r_clipped = clip(r(θ), 1-ε, 1+ε)"]
        surrogate["Compute surrogate objectives: L_CLIP"]
        dual_clip["Apply dual clip if specified"]
        optimize["Optimize policy and value functions"]
    end
    
    collect --> compute_adv
    compute_adv --> for_epoch
    for_epoch --> for_batch
    for_batch --> compute_ratio
    compute_ratio --> clip_ratio
    clip_ratio --> surrogate
    surrogate --> dual_clip
    dual_clip --> optimize
    optimize -.-> for_batch
    for_batch -.-> for_epoch
    for_epoch -.-> collect
```

Title: PPO Algorithm Workflow

Sources: [chapter1_overview/ppo.py:1-10](), [chapter1_overview/ppo.py:21-64]()

### Implementation

The PPO implementation in `ppo.py` introduces several key components:

1. The `ppo_policy_data` namedtuple for organizing input data
2. The `ppo_policy_error` function that computes the PPO loss with clipping
3. Optional dual clipping for negative advantages

The core implementation includes:

```mermaid
flowchart LR
    subgraph "ppo_policy_error Function Components"
        inputs["Inputs: logit_new, logit_old, action, adv, weight"]
        ratio["ratio = exp(logp_new - logp_old)"]
        surr1["surr1 = ratio * adv"]
        surr2["surr2 = clip(ratio, 1-ε, 1+ε) * adv"]
        dual_clip["(Optional) Apply dual clip"]
        policy_loss["policy_loss = -min(surr1, surr2).mean()"]
        entropy["entropy_loss = dist_new.entropy().mean()"]
        info["Compute approx_kl and clipfrac"]
    end
```

Title: PPO Policy Error Components

Sources: [chapter1_overview/ppo.py:21-64]()

Key code sections include:

```python
# Importance sampling weight: $$r(\theta) = \frac{\pi_{new}(a|s)}{\pi_{old}(a|s)}$$
ratio = torch.exp(logp_new - logp_old)

# Original surrogate objective: $$r(\theta) A^{\pi_{old}}(s, a)$$
surr1 = ratio * adv

# Clipped surrogate objective: $$clip(r(\theta), 1-\epsilon, 1+\epsilon) A^{\pi_{old}}(s, a)$$
surr2 = ratio.clamp(1 - clip_ratio, 1 + clip_ratio) * adv
```

Sources: [chapter1_overview/ppo.py:42-47]()

### Dual Clipping

PPO in this implementation also includes an optional dual clipping mechanism for negative advantages:

```python
# Dual clip proposed by https://arxiv.org/abs/1912.09729
# Only use dual_clip when adv < 0.
if dual_clip is not None:
    clip1 = torch.min(surr1, surr2)
    clip2 = torch.max(clip1, dual_clip * adv)
    policy_loss = -(torch.where(adv < 0, clip2, clip1) * weight).mean()
```

Sources: [chapter1_overview/ppo.py:48-53]()

Dual clipping addresses the issue where the standard clipping objective can still lead to excessive policy updates when advantages are negative.

## Algorithm Evolution and Relationships

The three algorithms presented here represent an evolution in reinforcement learning methods, each building upon and improving the previous:

```mermaid
graph TD
    subgraph "Algorithm Evolution"
        pg["Policy Gradient (PG)"]
        a2c["Advantage Actor-Critic (A2C)"]
        ppo["Proximal Policy Optimization (PPO)"]
        
        pg -->|"+ Value function baseline"| a2c
        a2c -->|"+ Trust region constraint"| ppo
        
        pg_obj["Objective: -log(π(a|s)) * G_t"]
        a2c_obj["Objective: -log(π(a|s)) * A(s,a)"]
        ppo_obj["Objective: min(r(θ)A(s,a), clip(r(θ))A(s,a))"]
        
        pg --- pg_obj
        a2c --- a2c_obj
        ppo --- ppo_obj
        
        pg_issue["Issue: High variance"]
        a2c_issue["Issue: Potentially large policy updates"]
        ppo_sol["Solution: Constrained policy updates"]
        
        pg --- pg_issue
        a2c --- a2c_issue
        ppo --- ppo_sol
    end
```

Title: Reinforcement Learning Algorithm Evolution

Sources: [chapter1_overview/pg.py:1-10](), [chapter1_overview/a2c.py:1-12](), [chapter1_overview/ppo.py:1-10]()

| Algorithm | Key Innovation | Objective Function | Primary Advantage |
|-----------|----------------|-------------------|-------------------|
| Policy Gradient | Direct policy optimization | -log(π(a\|s)) * G_t | Simplicity and theoretical guarantees |
| A2C | Value function baseline | -log(π(a\|s)) * A(s,a) | Reduced variance through advantage function |
| PPO | Trust region constraint | min(r(θ)A(s,a), clip(r(θ))A(s,a)) | Stable learning with constrained updates |

Sources: [chapter1_overview/pg.py:28-32](), [chapter1_overview/a2c.py:35-36](), [chapter1_overview/ppo.py:54-57]()

## Conclusion

These foundational reinforcement learning algorithms—Policy Gradient, Advantage Actor-Critic, and Proximal Policy Optimization—form the core of modern policy-based reinforcement learning. PPO, in particular, has become one of the most widely used algorithms due to its simplicity, efficiency, and stability.

The subsequent pages in this course build upon these foundations to explore various dimensions of reinforcement learning, including different action spaces, observation processing techniques, reward shaping methods, and optimization tricks specifically for PPO.

For more detailed implementations of these algorithms in specific contexts, see [PPO Implementation](#2.2) and [Action Spaces](#3).

---

