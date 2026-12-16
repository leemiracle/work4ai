<!-- source: DeepWiki mcp.deepwiki.com · repo taherfattahi/ppo-rocket-landing · page 3 PPO Algorithm · fetched 2026-12-07 -->

# PPO Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PPO.py](PPO.py)
- [README.md](README.md)
- [__pycache__/PPO.cpython-311.pyc](__pycache__/PPO.cpython-311.pyc)

</details>



This page documents the Proximal Policy Optimization (PPO) algorithm implementation used for training the rocket landing agent. PPO is a policy gradient method that improves upon traditional approaches by using a clipped surrogate objective, making it more stable and sample-efficient.

For details about the specific actor and critic neural network architectures, see [Actor-Critic Networks](#3.1). For information about how experiences are collected during training, see [Rollout Buffer and Experience Collection](#3.2).

## Algorithm Fundamentals

PPO addresses a key challenge in policy gradient methods: determining the appropriate step size for policy updates. Taking steps that are too large can lead to performance collapse, while steps that are too small result in slow learning. PPO solves this by using a clipped surrogate objective function:

```mermaid
graph TD
    subgraph "PPO Core Objective"
        objective["L<sup>CLIP</sup>(θ) = E[min(r<sub>t</sub>(θ)A<sub>t</sub>, clip(r<sub>t</sub>(θ), 1-ε, 1+ε)A<sub>t</sub>)]"]
    end

    subgraph "Probability Ratio"
        ratio["r<sub>t</sub>(θ) = π<sub>θ</sub>(a<sub>t</sub>|s<sub>t</sub>) / π<sub>θ_old</sub>(a<sub>t</sub>|s<sub>t</sub>)"]
    end
    
    objective --> advantage["Advantage Estimation: A<sub>t</sub>"]
    ratio --> objective
    advantage --> final["Policy Update via Gradient Ascent"]
    objective --> final
```

The clipping mechanism restricts the probability ratio to stay within the range [1-ε, 1+ε], preventing excessively large policy updates that might destabilize training.

Sources: [PPO.py:236-240](), [README.md:168-175]()

## Implementation Architecture

The PPO implementation consists of three main components that work together to enable efficient reinforcement learning:

```mermaid
classDiagram
    class PPO {
        -RolloutBuffer buffer
        -ActorCritic policy
        -ActorCritic policy_old
        -float gamma
        -float eps_clip
        -int K_epochs
        -Optimizer optimizer
        +select_action(state)
        +update()
        +save(checkpoint_path)
        +load(checkpoint_path)
    }
    
    class ActorCritic {
        -nn.Sequential actor
        -nn.Sequential critic
        -bool has_continuous_action_space
        -float action_var
        +act(state)
        +evaluate(state, action)
    }
    
    class RolloutBuffer {
        -actions[]
        -states[]
        -logprobs[]
        -rewards[]
        -state_values[]
        -is_terminals[]
        +clear()
    }
    
    PPO --> RolloutBuffer : stores experiences in
    PPO --> ActorCritic : maintains current policy
    PPO --> ActorCritic : maintains old policy
```

This architecture separates experience storage from policy representation and allows for stable policy updates through maintaining both current and old policy networks.

Sources: [PPO.py:20-35](), [PPO.py:38-121](), [PPO.py:124-258]()

## Experience Collection Process

Before updating the policy, the agent must interact with the environment to collect experiences. This process is handled by the `select_action` method:

```mermaid
flowchart LR
    state["Environment State"] --> policy["Policy Network (policy_old)"]
    policy --> distribution["Action Distribution"]
    distribution --> sample["Sample Action"]
    
    subgraph "Store Experience in Buffer"
        state2["State"] --> buffer["RolloutBuffer"]
        action["Action"] --> buffer
        logprob["Action Log Probability"] --> buffer
        value["State Value"] --> buffer
    end
    
    sample --> action
    sample --> logprob
    state --> state2
    policy --> value
```

The agent maintains separate paths for continuous and discrete action spaces:
- For continuous actions: Actor outputs action means, samples from a Multivariate Normal distribution
- For discrete actions: Actor outputs action probabilities, samples from a Categorical distribution

Sources: [PPO.py:175-198](), [PPO.py:86-100]()

## PPO Update Procedure

The core of PPO is its policy update mechanism, which happens after collecting sufficient experiences:

```mermaid
flowchart TD
    buffer["Experiences in RolloutBuffer"]
    buffer --> rewards["1. Calculate Discounted Rewards"]
    rewards --> normalize["2. Normalize Rewards"]
    normalize --> advantages["3. Compute Advantages"]
    
    subgraph "For K_epochs iterations"
        advantages --> evaluate["4. Evaluate Actions with Current Policy"]
        evaluate --> ratios["5. Calculate Probability Ratios"]
        ratios --> clip["6. Apply Clipping"]
        clip --> loss["7. Compute Combined Loss:
        Policy Loss + Value Loss - Entropy Bonus"]
        loss --> gradient["8. Compute Gradients"]
        gradient --> update["9. Update Network Parameters"]
    end
    
    update --> copy["10. Copy Updated Policy to Old Policy"]
    copy --> clear["11. Clear Buffer"]
```

The key steps in this procedure include:

1. **Monte Carlo Reward Calculation**: Compute discounted rewards working backwards through the trajectory
2. **Advantage Estimation**: Calculate advantages as the difference between rewards and value estimates
3. **Policy Evaluation**: Compute log probabilities and values for the collected state-action pairs
4. **Surrogate Loss Calculation**: Apply the clipped objective function to limit policy changes
5. **Policy Update**: Optimize the policy and value networks with the combined loss

Sources: [PPO.py:200-251](), [PPO.py:233-240]()

## Algorithm Implementation Details

Let's examine the specific implementation of key PPO components:

### Policy Ratio and Clipped Objective

The core of PPO is the calculation of probability ratios and the application of clipping:

```
# Finding the ratio (pi_theta / pi_theta_old)
ratios = torch.exp(logprobs - old_logprobs.detach())

# Finding Surrogate Loss  
surr1 = ratios * advantages
surr2 = torch.clamp(ratios, 1-self.eps_clip, 1+self.eps_clip) * advantages

# final loss of clipped objective PPO
loss = -torch.min(surr1, surr2) + 0.5 * self.MseLoss(state_values, rewards) - 0.01 * dist_entropy
```

This implementation follows the PPO paper closely, with the addition of a value function loss term and an entropy bonus for exploration.

Sources: [PPO.py:233-240]()

### Network Architecture

The Actor-Critic networks share a similar structure but with different outputs:

| Network | Architecture | Output Activation | Output Dimension |
|---------|--------------|-------------------|------------------|
| Actor (Discrete) | FC(state_dim, 64) → Tanh → FC(64, 64) → Tanh → FC(64, action_dim) | Softmax | action_dim |
| Actor (Continuous) | FC(state_dim, 64) → Tanh → FC(64, 64) → Tanh → FC(64, action_dim) | Tanh | action_dim |
| Critic | FC(state_dim, 64) → Tanh → FC(64, 64) → Tanh → FC(64, 1) | None | 1 |

These networks are relatively simple feed-forward neural networks with two hidden layers.

Sources: [PPO.py:48-73]()

## PPO Training Flow

The following diagram shows how the PPO algorithm integrates with the overall training process:

```mermaid
sequenceDiagram
    participant Train as train.py
    participant Agent as PPO Agent
    participant Env as Rocket Environment
    participant Buffer as RolloutBuffer
    
    Train->>Agent: Initialize(state_dim, action_dim, hyperparams)
    Train->>Env: Initialize
    
    loop For max_training_timesteps
        Env->>Train: Initial State
        
        loop For timesteps in episode
            Train->>Agent: select_action(state)
            Agent->>Buffer: Store state, action, logprob, value
            Agent->>Train: Return action
            Train->>Env: Step(action)
            Env->>Train: next_state, reward, done
            Train->>Agent: Store reward, done in buffer
        end
        
        alt If update_timestep reached
            Train->>Agent: update()
            Agent->>Agent: Calculate advantages
            loop For K_epochs
                Agent->>Agent: Compute surrogate loss
                Agent->>Agent: Backpropagate and update policy
            end
            Agent->>Agent: Copy policy to policy_old
        end
        
        Train->>Train: Log and save model if needed
    end
```

This sequence shows how the PPO agent integrates with the training loop, collecting experiences and periodically updating its policy.

Sources: [PPO.py:200-251](), [README.md:112-135]()

## Key Hyperparameters

The performance of PPO is influenced by several key hyperparameters:

| Parameter | Description | Typical Value | Impact |
|-----------|-------------|---------------|--------|
| `lr_actor` | Learning rate for actor network | 0.0003 | Controls policy update step size |
| `lr_critic` | Learning rate for critic network | 0.001 | Controls value function learning speed |
| `gamma` | Discount factor | 0.99 | Determines value of future rewards |
| `eps_clip` | Clipping parameter | 0.2 | Limits policy update magnitude |
| `K_epochs` | Policy update iterations | 4-80 | More epochs = more learning from same data |
| `action_std_init` | Initial action std (continuous only) | 0.6 | Controls exploration in continuous spaces |

These hyperparameters must be carefully tuned for specific environments to achieve optimal performance.

Sources: [PPO.py:125-147](), [README.md:213-225]()

## Saving and Loading Models

The PPO implementation provides methods to save trained models and load them for evaluation:

```python
# Saving model
def save(self, checkpoint_path):
    torch.save(self.policy_old.state_dict(), checkpoint_path)

# Loading model
def load(self, checkpoint_path):
    self.policy_old.load_state_dict(torch.load(checkpoint_path, map_location=lambda storage, loc: storage))
    self.policy.load_state_dict(torch.load(checkpoint_path, map_location=lambda storage, loc: storage))
```

This allows for the persistence of trained policies, which can later be used for testing or as starting points for further training.

Sources: [PPO.py:253-258]()

## PPO Advantages for Rocket Landing

PPO offers several advantages for the rocket landing task:

1. **Sample Efficiency**: Makes good use of collected experiences through multiple policy update iterations
2. **Stability**: Clipped objective prevents destructive policy updates
3. **Flexibility**: Handles both discrete action spaces (like the rocket's thrust levels and nozzle angles)
4. **Simplicity**: Relatively straightforward implementation compared to other advanced RL methods

These characteristics make PPO well-suited for complex control tasks like rocket landing, where sample efficiency and stability are critical.

Sources: [README.md:56-64](), [README.md:168-175]()

---

