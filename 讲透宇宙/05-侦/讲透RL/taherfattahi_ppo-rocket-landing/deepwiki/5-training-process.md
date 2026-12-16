<!-- source: DeepWiki mcp.deepwiki.com · repo taherfattahi/ppo-rocket-landing · page 5 Training Process · fetched 2026-12-07 -->

# Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PPO.py](PPO.py)
- [README.md](README.md)

</details>



This document explains the training process used in the PPO Rocket Landing project. It covers the complete workflow of training a reinforcement learning agent using the Proximal Policy Optimization (PPO) algorithm to control a rocket for hover or landing tasks. For details about specific hyperparameter configurations, see [Hyperparameter Configuration](#5.1), and for information about testing the trained agent, see [Testing and Evaluation](#5.2).

## Training Workflow Overview

The training process follows an iterative loop where the agent interacts with the environment, collects experiences, and periodically updates its policy. This process continues until a specified number of training timesteps is reached.

```mermaid
flowchart TD
    subgraph "Training Workflow"
        initialize["Initialize PPO Agent and Environment"]
        collect["Collect Experiences"]
        update["Update Policy"]
        checkpoint["Save Checkpoint and Log Progress"]
        terminate["Training Complete"]

        initialize --> collect
        collect --> cond{{"Enough steps for update?"}}
        cond -->|"Yes"| update
        cond -->|"No"| collect
        update --> checkpoint
        checkpoint --> cond2{{"Max timesteps reached?"}}
        cond2 -->|"No"| collect
        cond2 -->|"Yes"| terminate
    end
```

Sources: [README.md:115-128](), [PPO.py:124-152]()

## PPO Components and Data Flow

The PPO implementation consists of key components that work together during the training process.

```mermaid
graph TD
    subgraph "Experience Collection"
        state["State"]
        action["Action"]
        reward["Reward"]
        next_state["Next State"]
        terminal["Terminal Signal"]
    end

    subgraph "PPO Agent"
        actor["Actor Network"]
        critic["Critic Network"]
        buffer["Rollout Buffer"]
        optimizer["Optimizer"]
        policy_old["Old Policy"]
    end

    subgraph "Policy Update"
        compute_returns["Compute Returns"]
        advantage["Calculate Advantages"]
        surrogate_loss["Compute Surrogate Loss"]
        apply_updates["Apply Gradient Updates"]
        copy_weights["Copy New Weights to Old Policy"]
    end

    state --> actor
    actor --> action
    action --> reward
    reward --> buffer
    state --> critic
    critic --> value["State Value"]
    value --> buffer
    action --> buffer
    state --> buffer
    
    buffer --> compute_returns
    compute_returns --> advantage
    advantage --> surrogate_loss
    surrogate_loss --> apply_updates
    apply_updates --> copy_weights
    copy_weights --> policy_old
```

Sources: [PPO.py:20-35](), [PPO.py:38-121](), [PPO.py:124-152]()

## Experience Collection Process

The agent collects experiences through interactions with the environment, storing them in a rollout buffer for later policy updates.

```mermaid
sequenceDiagram
    participant Agent as "PPO Agent"
    participant Env as "Rocket Environment"
    participant Buffer as "Rollout Buffer"
    
    Agent->>Env: Reset environment
    Env->>Agent: Initial state
    
    loop for each episode step
        Agent->>Agent: select_action(state)
        Agent->>Buffer: Store state
        Agent->>Env: Execute action
        Env->>Agent: Next state, reward, done
        Agent->>Buffer: Store action, logprob, reward, done
        
        alt if done or max_ep_len
            Env->>Agent: Reset environment
            Env->>Agent: New initial state
        end
    end
```

Sources: [PPO.py:175-198]()

## Policy Update Process

When enough experiences are collected, the agent updates its policy using the PPO algorithm, which involves computing returns, advantages, and the surrogate loss.

```mermaid
graph TD
    subgraph "PPO Update"
        direction TB
        buffer["Collect experiences in buffer"]
        returns["Compute discounted returns"]
        normalize["Normalize rewards"]
        advantages["Calculate advantages"]
        
        subgraph "K_epochs iterations"
            evaluate["Evaluate actions and values"]
            ratios["Compute probability ratios"]
            surr1["Compute surr1 = ratios * advantages"]
            surr2["Compute surr2 = clipped_ratios * advantages"]
            loss["Compute final PPO loss"]
            gradient["Take gradient step"]
        end
        
        copy["Copy new weights to old policy"]
        clear["Clear buffer"]
    end
    
    buffer --> returns
    returns --> normalize
    normalize --> advantages
    advantages --> evaluate
    evaluate --> ratios
    ratios --> surr1
    ratios --> surr2
    surr1 --> loss
    surr2 --> loss
    loss --> gradient
    gradient -->|"After K epochs"| copy
    copy --> clear
```

Sources: [PPO.py:200-251]()

## Implementation Details

### Core Training Loop

The training process is implemented in `train.py` and follows these steps:

1. Initialize the environment and PPO agent
2. Set training parameters
3. For each episode:
   - Reset the environment
   - For each step in the episode:
     - Select an action using the current policy
     - Execute the action in the environment
     - Collect the reward and next state
     - Store the experience in the rollout buffer
   - If enough experiences are collected, update the policy
   - Log and visualize training progress
   - Save model checkpoints periodically

The core training loop handles both terminated episodes and reaching the maximum episode length. When either happens, the environment is reset to start a new episode while maintaining the overall timestep count.

### RolloutBuffer Implementation

The `RolloutBuffer` class stores experiences collected during training:

```python
class RolloutBuffer:
    def __init__(self):
        self.actions = []
        self.states = []
        self.logprobs = []
        self.rewards = []
        self.state_values = []
        self.is_terminals = []
    
    def clear(self):
        del self.actions[:]
        del self.states[:]
        del self.logprobs[:]
        del self.rewards[:]
        del self.state_values[:]
        del self.is_terminals[:]
```

The buffer accumulates experiences until a policy update is performed, after which it's cleared to collect new experiences.

Sources: [PPO.py:20-35]()

### PPO Update Algorithm

The PPO update is the core of the training process. It optimizes the policy based on collected experiences:

1. Calculate discounted returns (rewards-to-go) for each timestep
2. Normalize the rewards for stability
3. For K_epochs:
   - Evaluate actions and values using the current policy
   - Compute probability ratios (π_θ / π_θ_old)
   - Compute surrogate loss with clipping
   - Compute value function loss and entropy bonus
   - Take a gradient step to minimize the total loss
4. Copy new policy weights to old policy
5. Clear the buffer

The clipped surrogate objective is a key aspect of PPO that helps maintain stable training by preventing too large policy updates.

Sources: [PPO.py:200-251]()

## Hyperparameters

The training process is controlled by several hyperparameters:

| Parameter Category | Parameter Name | Description |
|--------------------|----------------|-------------|
| **Environment Parameters** | `env_name` | Name of the environment ("RocketLanding") |
| | `task` | Task type ('hover' or 'landing') |
| | `max_ep_len` | Maximum timesteps per episode |
| | `max_training_timesteps` | Total training timesteps |
| **PPO Algorithm Parameters** | `update_timestep` | Timesteps between policy updates |
| | `K_epochs` | Number of epochs for each PPO update |
| | `eps_clip` | Clipping parameter for PPO |
| | `gamma` | Discount factor for future rewards |
| | `lr_actor` | Learning rate for the actor network |
| | `lr_critic` | Learning rate for the critic network |
| **Logging Parameters** | `print_freq` | Frequency of printing average reward |
| | `log_freq` | Frequency of logging average reward |
| | `save_model_freq` | Frequency of saving the model |

These hyperparameters can be adjusted in `train.py` to experiment with different training configurations and potentially improve performance.

Sources: [README.md:204-225]()

## Monitoring Training Progress

During training, progress is monitored through several mechanisms:

1. **Console Output**: Training metrics like average episode rewards, episode lengths, and timesteps are printed to the console periodically.

2. **Real-time Plotting**: A live plot shows the moving average reward and reward variability, updating as training progresses.

3. **Logging**: Training metrics are logged to files in the `PPO_logs` directory for later analysis.

4. **Model Checkpoints**: The trained model is saved periodically in the `PPO_preTrained` directory, allowing for training to be resumed or the model to be tested later.

```mermaid
graph LR
    subgraph "Training Progress Monitoring"
        train["train.py"]
        
        subgraph "Outputs"
            console["Console Output"]
            plot["Real-time Plot"]
            logs["Log Files"]
            models["Model Checkpoints"]
        end
    end
    
    train --> console
    train --> plot
    train --> logs
    train --> models
```

The training progress metrics help track the agent's performance improvement over time and identify potential issues in the learning process.

Sources: [README.md:124-128](), [README.md:222-225]()

## Training Outcomes

A successful training process should result in:

1. Increasing average episode rewards over time
2. Decreasing reward variability as the policy becomes more stable
3. A trained model capable of performing the task (hover or landing) effectively
4. Training logs for analysis and visualization
5. Model checkpoints that can be loaded for testing or further training

The final trained model can be evaluated using the `test.py` script to visualize the agent's performance on the task.

Sources: [README.md:230-231]()

---

