<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/PPOxFamily · extra page Policy Gradient and A2C · fetched 2026-12-07 -->

# Policy Gradient and A2C

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter1_overview/a2c.py](chapter1_overview/a2c.py)
- [chapter1_overview/pg.py](chapter1_overview/pg.py)

</details>



This document explains the Policy Gradient (PG) and Advantage Actor-Critic (A2C) algorithms, which are fundamental reinforcement learning methods that serve as predecessors to Proximal Policy Optimization (PPO). Both algorithms represent core policy-based methods in reinforcement learning, with A2C addressing some limitations of the basic Policy Gradient approach. For information about the specific implementation of PPO, see [PPO Implementation](#2.2).

## Algorithm Overview

```mermaid
graph TD
    subgraph "Policy-Based Methods"
        PG["Policy Gradient (REINFORCE)"]
        A2C["Advantage Actor-Critic (A2C)"]
        PPO["Proximal Policy Optimization (PPO)"]
        
        PG -->|"Adds baseline"| A2C
        A2C -->|"Adds trust region"| PPO
    end

    subgraph "Algorithm Components"
        PGLoss["Policy Loss: -log(π(a|s)) * G_t"]
        A2CLoss["Policy Loss: -log(π(a|s)) * A(s,a)"]
        ValueLoss["Value Loss: (G_t - V(s))²"]
        Entropy["Entropy Bonus: Σπ(a|s)log(π(a|s))"]
        
        PG --> PGLoss
        PG --> Entropy
        A2C --> A2CLoss
        A2C --> ValueLoss
        A2C --> Entropy
    end
```

Sources: [chapter1_overview/pg.py:18-34](), [chapter1_overview/a2c.py:21-42]()

## Policy Gradient (REINFORCE)

Policy Gradient, also known as REINFORCE, is a classic policy-based reinforcement learning algorithm that directly optimizes the policy parameters by performing gradient ascent on the expected return.

### Theoretical Foundation

The central idea of Policy Gradient is to update the policy in the direction that increases the probability of actions that lead to higher returns. The objective is to maximize the expected return:

J(θ) = E_τ∼π_θ [R(τ)]

Where:
- θ represents the policy parameters
- τ is a trajectory (sequence of states and actions)
- R(τ) is the return (cumulative reward) of trajectory τ

The policy gradient theorem provides a way to compute the gradient of this objective:

∇_θ J(θ) = E_τ∼π_θ [∇_θ log π_θ(a|s) · G_t]

This leads to the Policy Gradient loss function:

L(θ) = -log(π_θ(a|s)) · G_t

### Implementation in PPOxFamily

The Policy Gradient implementation in the repository is found in `pg.py`:

```mermaid
graph TD
    subgraph "Policy Gradient Implementation"
        input["Input: logit, action, return_"]
        dist["Create categorical distribution from logits"]
        logprob["Calculate log probabilities: log(π(a|s))"]
        ploss["Calculate policy loss: -(log_prob * return_).mean()"]
        entropy["Calculate entropy bonus: dist.entropy().mean()"]
        output["Output: policy_loss, entropy_loss"]
        
        input --> dist
        dist --> logprob
        logprob --> ploss
        dist --> entropy
        ploss --> output
        entropy --> output
    end
```

Sources: [chapter1_overview/pg.py:18-34]()

The core implementation in the repository uses a namedtuple structure `pg_data` to pass data and returns a `pg_loss` namedtuple containing:
- Policy loss: `-log(π(a|s)) * G_t`
- Entropy loss: The entropy of the policy distribution, which serves as a regularization term to encourage exploration

The function `pg_error` takes logits (unnormalized action probabilities), actions, and returns as input and computes these losses.

## Advantage Actor-Critic (A2C)

A2C improves upon the basic Policy Gradient method by introducing a value function baseline to reduce variance in gradient estimates while maintaining an unbiased estimator.

### Theoretical Foundation

The key innovation in A2C is using an advantage function A(s,a) instead of the raw return G_t:

A(s,a) = Q(s,a) - V(s)

Where:
- Q(s,a) is the action-value function (expected return from taking action a in state s)
- V(s) is the state-value function (expected return from state s)

In practice, the advantage is often approximated as: G_t - V(s), where G_t is the empirical return.

The A2C loss has two main components:
1. Policy loss: -log(π(a|s)) * A(s,a)
2. Value loss: (G_t - V(s))²

### Implementation in PPOxFamily

The A2C implementation in the repository is found in `a2c.py`:

```mermaid
graph TD
    subgraph "A2C Implementation"
        input["Input: logit, action, value, adv, return_, weight"]
        dist["Create categorical distribution from logits"]
        logprob["Calculate log probabilities: log(π(a|s))"]
        ploss["Calculate policy loss: -(logp * adv * weight).mean()"]
        vloss["Calculate value loss: F.mse_loss(return_, value) * weight"]
        entropy["Calculate entropy bonus: (dist.entropy() * weight).mean()"]
        output["Output: policy_loss, value_loss, entropy_loss"]
        
        input --> dist
        dist --> logprob
        logprob --> ploss
        input --> vloss
        dist --> entropy
        ploss --> output
        vloss --> output
        entropy --> output
    end
```

Sources: [chapter1_overview/a2c.py:21-42]()

The key components of the A2C implementation include:

1. **Data Structure**: Uses `a2c_data` namedtuple to pass:
   - `logit`: Action distribution logits
   - `action`: Selected actions
   - `value`: Value function estimates
   - `adv`: Advantage estimates
   - `return_`: Empirical returns
   - `weight`: Optional importance weights

2. **Loss Components**:
   - Policy loss: `-(logp * adv * weight).mean()`
   - Value loss: `(F.mse_loss(return_, value, reduction='none') * weight).mean()`
   - Entropy loss: `(dist.entropy() * weight).mean()`

3. **Return Structure**: `a2c_loss` namedtuple containing all three loss components

## Comparison and Relationship to PPO

| Algorithm | Core Loss | Variance Reduction | Value Function | Key Advantages | Limitations |
|-----------|-----------|-------------------|----------------|----------------|-------------|
| Policy Gradient | `-log(π(a\|s)) * G_t` | None | No | Simplicity, Directness | High variance, Sample inefficiency |
| A2C | `-log(π(a\|s)) * A(s,a)` | Baseline subtraction | Yes | Lower variance, Better stability | Still sensitive to step size, Can diverge |
| PPO | Clipped objective with advantage | Baseline & clipping | Yes | More stable, Sample efficient | More complex implementation |

The progression from PG to A2C to PPO represents an evolution in policy-based methods:

1. **Policy Gradient** provides the fundamental approach of directly optimizing policy parameters.
2. **A2C** reduces variance by introducing a value function baseline and advantage estimation.
3. **PPO** (covered in [section 2.2](#2.2)) further improves stability by introducing a trust region constraint through clipping.

```mermaid
graph LR
    subgraph "Algorithm Evolution"
        PG["Policy Gradient"]
        A2C["Advantage Actor-Critic"]
        PPO["Proximal Policy Optimization"]
        
        PG -->|"Adds value baseline\nReduces variance"| A2C
        A2C -->|"Adds trust region\nImproves stability"| PPO
    end

    subgraph "Code Implementation"
        pg_error["pg_error()"]
        a2c_error["a2c_error()"]
        ppo_error["ppo_error()"]
        
        PG --- pg_error
        A2C --- a2c_error
        PPO --- ppo_error
    end
```

Sources: [chapter1_overview/pg.py:18-34](), [chapter1_overview/a2c.py:21-42]()

## Implementation Details

### Data Structures

Both algorithms use namedtuples to organize their inputs and outputs:

**Policy Gradient:**
```python
pg_data = namedtuple('pg_data', ['logit', 'action', 'return_'])
pg_loss = namedtuple('pg_loss', ['policy_loss', 'entropy_loss'])
```

**Advantage Actor-Critic:**
```python
a2c_data = namedtuple('a2c_data', ['logit', 'action', 'value', 'adv', 'return_', 'weight'])
a2c_loss = namedtuple('a2c_loss', ['policy_loss', 'value_loss', 'entropy_loss'])
```

Sources: [chapter1_overview/pg.py:14-15](), [chapter1_overview/a2c.py:17-18]()

### Computation Flow

Both algorithms follow a similar pattern:
1. Take inputs (policy distribution parameters, actions, returns/advantages)
2. Create a probability distribution (Categorical for discrete actions)
3. Calculate log probabilities of the selected actions
4. Compute losses (policy, value, entropy)
5. Return losses as a structured object

The main differences lie in:
1. A2C's additional value function component
2. A2C's use of advantage estimates instead of raw returns
3. A2C's support for importance weighting

This foundational understanding of PG and A2C is crucial for comprehending the more advanced PPO algorithm, which builds upon these concepts while addressing their limitations.

---

