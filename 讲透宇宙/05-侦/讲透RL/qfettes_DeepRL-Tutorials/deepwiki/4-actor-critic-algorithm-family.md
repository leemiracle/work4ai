<!-- source: DeepWiki mcp.deepwiki.com · repo qfettes/DeepRL-Tutorials · page 4 Actor-Critic Algorithm Family · fetched 2026-11-13 -->

# Actor-Critic Algorithm Family

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [12.A2C.ipynb](12.A2C.ipynb)
- [13.GAE.ipynb](13.GAE.ipynb)
- [14.PPO.ipynb](14.PPO.ipynb)
- [README.md](README.md)
- [a2c_devel.py](a2c_devel.py)
- [agents/PPO.py](agents/PPO.py)
- [results.png](results.png)
- [utils/RolloutStorage.py](utils/RolloutStorage.py)
- [utils/plot.py](utils/plot.py)

</details>



This page covers the actor-critic family of policy gradient algorithms implemented in the DeepRL-Tutorials repository, including Advantage Actor-Critic (A2C) and Proximal Policy Optimization (PPO). These algorithms combine value-based and policy-based methods by learning both a policy (actor) and a value function (critic) simultaneously.

For specific implementation details of A2C, see [Advantage Actor-Critic (A2C)](#4.1). For PPO implementation details, see [Proximal Policy Optimization (PPO)](#4.2). For value-based methods like DQN, see [Deep Q-Network (DQN) Algorithm Family](#3).

## Algorithm Overview

Actor-critic methods maintain two neural networks: an actor that outputs action probabilities and a critic that estimates state values. The critic is used to reduce the variance of policy gradient estimates, making training more stable than pure policy gradient methods like REINFORCE.

The implemented algorithms use on-policy learning, collecting experience through parallel environment interactions and updating the policy using the collected trajectories. Both A2C and PPO share the same core architecture but differ in their policy update mechanisms.

## Architecture Overview

```mermaid
graph TB
    subgraph "Training Loop"
        ENV["Environment"] --> COLLECT["Experience Collection"]
        COLLECT --> ROLLOUT["RolloutStorage"]
        ROLLOUT --> UPDATE["Policy Update"]
        UPDATE --> ENV
    end
    
    subgraph "Neural Networks"
        ACTOR["Actor (Policy)"] --> ACTORCRITIC["ActorCritic Network"]
        CRITIC["Critic (Value)"] --> ACTORCRITIC
    end
    
    subgraph "Algorithms"
        A2C["A2C Model"] --> BASEAGENT["BaseAgent"]
        PPO["PPO Model"] --> A2C
    end
    
    subgraph "Infrastructure"
        CONFIG["Config"] --> ROLLOUT
        CONFIG --> A2C
        CONFIG --> PPO
        PLOTTING["plot.py"] --> TRAINING["Training Monitoring"]
    end
    
    ACTORCRITIC --> A2C
    ACTORCRITIC --> PPO
    ROLLOUT --> UPDATE
```

Sources: [a2c_devel.py:1-159](), [12.A2C.ipynb:1-329](), [14.PPO.ipynb:1-256](), [agents/PPO.py:1-77]()

## Core Components

```mermaid
graph TB
    subgraph "RolloutStorage Class"
        OBSERVATIONS["observations"] --> ROLLOUT_STORAGE["RolloutStorage"]
        REWARDS["rewards"] --> ROLLOUT_STORAGE
        VALUES["value_preds"] --> ROLLOUT_STORAGE
        ACTIONS["actions"] --> ROLLOUT_STORAGE
        LOGPROBS["action_log_probs"] --> ROLLOUT_STORAGE
        MASKS["masks"] --> ROLLOUT_STORAGE
        RETURNS["returns"] --> ROLLOUT_STORAGE
    end
    
    subgraph "ActorCritic Network"
        CONV1["conv1"] --> FEATURES["Feature Extraction"]
        CONV2["conv2"] --> FEATURES
        CONV3["conv3"] --> FEATURES
        FC1["fc1"] --> FEATURES
        FEATURES --> ACTOR_LINEAR["actor_linear"]
        FEATURES --> CRITIC_LINEAR["critic_linear"]
    end
    
    subgraph "Training Methods"
        COMPUTE_RETURNS["compute_returns()"] --> GAE["GAE Computation"]
        EVALUATE_ACTIONS["evaluate_actions()"] --> POLICY_EVAL["Policy Evaluation"]
        GET_ACTION["get_action()"] --> ACTION_SAMPLING["Action Sampling"]
        UPDATE["update()"] --> LOSS_COMPUTATION["Loss Computation"]
    end
    
    subgraph "PPO Extensions"
        FEED_FORWARD_GEN["feed_forward_generator()"] --> MINIBATCH["Mini-batch Sampling"]
        CLIP_PARAM["clip_param"] --> CLIPPED_LOSS["Clipped Surrogate Loss"]
    end
    
    ROLLOUT_STORAGE --> COMPUTE_RETURNS
    ACTORCRITIC --> EVALUATE_ACTIONS
    GAE --> UPDATE
    MINIBATCH --> UPDATE
```

Sources: [utils/RolloutStorage.py:4-65](), [12.A2C.ipynb:150-195](), [agents/PPO.py:27-77]()

## Implementation Hierarchy

The actor-critic algorithms follow a clear inheritance structure:

| Class | File | Purpose |
|-------|------|---------|
| `BaseAgent` | `agents/BaseAgent.py` | Base functionality for all RL agents |
| `A2C.Model` | `agents/A2C.py`, `12.A2C.ipynb` | Advantage Actor-Critic implementation |
| `PPO.Model` | `agents/PPO.py`, `14.PPO.ipynb` | PPO extending A2C with clipped updates |

The `PPO.Model` class inherits from `A2C.Model`, reusing the core actor-critic functionality while overriding the `update()` and `compute_loss()` methods to implement the clipped surrogate objective.

## Experience Collection and Storage

Both algorithms use the `RolloutStorage` class to collect and manage experience data:

```mermaid
graph LR
    subgraph "Data Collection Flow"
        STEP1["observations[t]"] --> NETWORK["ActorCritic Network"]
        NETWORK --> ACTION["actions[t]"]
        NETWORK --> VALUE["value_preds[t]"]
        ACTION --> ENV["Environment"]
        ENV --> REWARD["rewards[t]"]
        ENV --> NEXT_OBS["observations[t+1]"]
        REWARD --> INSERT["insert()"]
        NEXT_OBS --> INSERT
        VALUE --> INSERT
        ACTION --> INSERT
    end
    
    subgraph "Return Computation"
        INSERT --> COMPUTE["compute_returns()"]
        COMPUTE --> GAE_CHECK{"USE_GAE?"}
        GAE_CHECK -->|"Yes"| GAE_CALC["GAE Calculation"]
        GAE_CHECK -->|"No"| SIMPLE_CALC["Simple TD Return"]
        GAE_CALC --> RETURNS["returns[t]"]
        SIMPLE_CALC --> RETURNS
    end
```

Sources: [utils/RolloutStorage.py:19-45](), [14.PPO.ipynb:110-151]()

## Key Differences Between A2C and PPO

| Aspect | A2C | PPO |
|--------|-----|-----|
| **Update Frequency** | Single update per rollout | Multiple epochs with mini-batches |
| **Objective Function** | Standard policy gradient | Clipped surrogate objective |
| **Optimizer** | RMSprop | Adam |
| **Advantage Estimation** | Simple or GAE | GAE with normalization |
| **Implementation** | [12.A2C.ipynb:210-329]() | [14.PPO.ipynb:187-256]() |

## Training Configuration

Both algorithms share common hyperparameters managed through the `Config` class:

| Parameter | A2C Default | PPO Default | Purpose |
|-----------|-------------|-------------|---------|
| `num_agents` | 16 | 8 | Parallel environments |
| `rollout` | 5 | 128 | Steps per rollout |
| `GAMMA` | 0.99 | 0.99 | Discount factor |
| `LR` | 7e-4 | 7e-4 | Learning rate |
| `entropy_loss_weight` | 0.01 | 0.01 | Entropy regularization |
| `ppo_epoch` | N/A | 3 | PPO update epochs |
| `num_mini_batch` | N/A | 32 | PPO mini-batch count |

Sources: [12.A2C.ipynb:60-88](), [14.PPO.ipynb:60-95](), [a2c_devel.py:39-60]()

---

