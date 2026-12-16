<!-- source: DeepWiki mcp.deepwiki.com · repo yukezhu/tensorflow-reinforce · page 2 Core Algorithm Implementations · fetched 2026-12-07 -->

# Core Algorithm Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rl/neural_q_learner.py](rl/neural_q_learner.py)
- [rl/pg_actor_critic.py](rl/pg_actor_critic.py)
- [rl/pg_reinforce.py](rl/pg_reinforce.py)

</details>



This document provides a comprehensive overview of the reinforcement learning algorithms implemented in the `rl/` module. The implementations include both value-based and policy-based methods, covering classic approaches like Q-learning as well as modern deep reinforcement learning techniques. Each algorithm is implemented as a standalone class with standardized interfaces for training and action selection.

For environment-specific training examples that demonstrate these algorithms in action, see [Training Examples and Usage](#3). For supporting infrastructure like experience replay, see [Supporting Infrastructure](#4).

## Algorithm Classification and Core Classes

The framework implements reinforcement learning algorithms across two primary learning paradigms, with each algorithm encapsulated in its own class:

```mermaid
graph TB
    subgraph "Value-Based Methods"
        NQL["NeuralQLearner<br/>rl/neural_q_learner.py<br/>Deep Q-Networks"]
        TQL["QLearner<br/>rl/tabular_q_learner.py<br/>Tabular Q-Learning"]
    end
    
    subgraph "Policy-Based Methods"
        PGR["PolicyGradientREINFORCE<br/>rl/pg_reinforce.py<br/>REINFORCE Algorithm"]
        PGAC["PolicyGradientActorCritic<br/>rl/pg_actor_critic.py<br/>Actor-Critic Method"]
        PGDDPG["PolicyGradientDDPG<br/>rl/pg_ddpg.py<br/>DDPG for Continuous Control"]
    end
    
    subgraph "Supporting Infrastructure"
        RB["ReplayBuffer<br/>rl/replay_buffer.py<br/>Experience Storage"]
    end
    
    NQL -.->|"uses"| RB
    PGDDPG -.->|"uses"| RB
    
    subgraph "Action Space Compatibility"
        DISCRETE["Discrete Actions<br/>0, 1, 2, ..."]
        CONTINUOUS["Continuous Actions<br/>Real-valued vectors"]
    end
    
    NQL --> DISCRETE
    TQL --> DISCRETE
    PGR --> DISCRETE
    PGAC --> DISCRETE
    PGDDPG --> CONTINUOUS
```

**Sources:** [README.md:10-18](), [rl/neural_q_learner.py:6](), [rl/pg_reinforce.py:5](), [rl/pg_actor_critic.py:5]()

## Common Interface Pattern

All algorithm implementations follow a consistent interface pattern with standardized method signatures and initialization parameters:

```mermaid
graph LR
    subgraph "Algorithm Interface"
        INIT["__init__()<br/>• session<br/>• optimizer<br/>• network(s)<br/>• hyperparameters"]
        ACTION["Action Selection<br/>• sampleAction() / eGreedyAction()<br/>• Exploration strategies"]
        STORE["Experience Storage<br/>• storeRollout() / storeExperience()<br/>• Buffer management"]
        UPDATE["Model Updates<br/>• updateModel()<br/>• Gradient computation<br/>• Network updates"]
        RESET["resetModel()<br/>• Variable reinitialization<br/>• Exploration reset"]
    end
    
    INIT --> ACTION
    ACTION --> STORE
    STORE --> UPDATE
    UPDATE --> ACTION
    RESET -.-> INIT
```

**Sources:** [rl/pg_reinforce.py:7-19](), [rl/pg_actor_critic.py:7-20](), [rl/neural_q_learner.py:8-25]()

## Value-Based Methods

### Neural Q-Learning (DQN/DDQN)

The `NeuralQLearner` class implements both Deep Q-Network (DQN) and Double Deep Q-Network (DDQN) algorithms through a configurable architecture:

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| Q-Network | `q_network` parameter | Action-value function approximation |
| Target Network | `target_network` scope | Stable Q-learning targets |
| Experience Replay | `ReplayBuffer` integration | Off-policy learning |
| Double Q-Learning | `double_q_learning` flag | Reduced overestimation bias |

The class uses separate networks for action selection and evaluation when `double_q_learning=True`, implementing the Double DQN algorithm where action selection uses the main Q-network while action evaluation uses the target network.

**Sources:** [rl/neural_q_learner.py:6-26](), [rl/neural_q_learner.py:88-100]()

### Tabular Q-Learning

The `QLearner` class provides a tabular implementation for discrete state-action spaces, suitable for environments where states can be enumerated or discretized.

**Sources:** [README.md:13]()

## Policy-Based Methods

### REINFORCE Policy Gradient

The `PolicyGradientREINFORCE` class implements the classic REINFORCE algorithm using Monte Carlo policy gradients:

```mermaid
graph TD
    subgraph "REINFORCE Architecture"
        PN["policy_network<br/>Neural network function"]
        STATES["states placeholder<br/>tf.placeholder(tf.float32)"]
        ACTIONS["taken_actions placeholder<br/>tf.placeholder(tf.int32)"]
        REWARDS["discounted_rewards placeholder<br/>tf.placeholder(tf.float32)"]
        
        STATES --> PN
        PN --> LOGPROBS["logprobs<br/>Action probabilities"]
        LOGPROBS --> CELOSS["cross_entropy_loss<br/>Policy gradient computation"]
        ACTIONS --> CELOSS
        CELOSS --> PG["pg_loss<br/>Policy gradient loss"]
        
        REWARDS --> GRAD["Gradient weighting<br/>grad * discounted_rewards"]
        PG --> GRAD
    end
```

Key characteristics:
- **Rollout Buffer**: Stores complete episodes in `state_buffer`, `action_buffer`, and `reward_buffer`
- **Reward Normalization**: Uses running statistics to normalize discounted rewards
- **Exploration**: Implements epsilon-greedy exploration with linear annealing

**Sources:** [rl/pg_reinforce.py:45-52](), [rl/pg_reinforce.py:114-116](), [rl/pg_reinforce.py:171-174]()

### Actor-Critic Methods

The `PolicyGradientActorCritic` class extends REINFORCE by adding a value function to reduce variance:

```mermaid
graph TD
    subgraph "Actor-Critic Architecture"
        AN["actor_network<br/>Policy function"]
        CN["critic_network<br/>Value function"]
        
        STATES["states"] --> AN
        STATES --> CN
        
        AN --> ACTOR_OUT["policy_outputs<br/>Action probabilities"]
        CN --> CRITIC_OUT["value_outputs<br/>State values"]
        
        ACTOR_OUT --> ACTOR_LOSS["actor_loss<br/>Policy gradient loss"]
        CRITIC_OUT --> CRITIC_LOSS["critic_loss<br/>Value function loss"]
        
        ADVANTAGES["advantages<br/>R - V(s)"] --> ACTOR_GRAD["Actor gradients<br/>weighted by advantages"]
        ACTOR_LOSS --> ACTOR_GRAD
        
        CRITIC_LOSS --> CRITIC_GRAD["Critic gradients<br/>MSE loss"]
        
        ACTOR_GRAD --> COMBINED["Combined gradients"]
        CRITIC_GRAD --> COMBINED
    end
```

The actor-critic approach computes advantages as `advantages = tf.reduce_sum(self.discounted_rewards - self.estimated_values)` and uses these to weight policy gradients, providing lower variance updates compared to REINFORCE.

**Sources:** [rl/pg_actor_critic.py:28-29](), [rl/pg_actor_critic.py:117](), [rl/pg_actor_critic.py:124-127]()

### Deep Deterministic Policy Gradient (DDPG)

The `PolicyGradientDDPG` class implements DDPG for continuous action spaces, combining actor-critic methods with deterministic policies and experience replay.

**Sources:** [README.md:18]()

## Training and Update Mechanisms

### Gradient Computation and Clipping

All policy-based methods implement gradient clipping to prevent exploding gradients:

```mermaid
graph LR
    subgraph "Gradient Processing Pipeline"
        COMPUTE["compute_gradients()<br/>Optimizer computation"]
        WEIGHT["Gradient Weighting<br/>• Policy: discounted_rewards<br/>• Actor-Critic: advantages"]
        CLIP["Gradient Clipping<br/>tf.clip_by_norm(grad, max_gradient)"]
        APPLY["apply_gradients()<br/>Parameter updates"]
    end
    
    COMPUTE --> WEIGHT
    WEIGHT --> CLIP
    CLIP --> APPLY
```

**Sources:** [rl/pg_reinforce.py:114-116](), [rl/pg_actor_critic.py:133-136](), [rl/neural_q_learner.py:127-129]()

### Exploration Strategies

The framework implements different exploration strategies depending on the algorithm:

| Algorithm | Exploration Method | Implementation |
|-----------|-------------------|----------------|
| `NeuralQLearner` | ε-greedy | `eGreedyAction()` method |
| `PolicyGradientREINFORCE` | ε-greedy + stochastic policy | `sampleAction()` method |
| `PolicyGradientActorCritic` | ε-greedy + stochastic policy | `sampleAction()` method |

All algorithms implement linear exploration annealing through the `annealExploration()` method, reducing exploration probability from `init_exp` to `final_exp` over `anneal_steps` training iterations.

**Sources:** [rl/neural_q_learner.py:164-168](), [rl/pg_reinforce.py:149-156](), [rl/pg_actor_critic.py:171-178](), [rl/pg_reinforce.py:210-212]()

---

