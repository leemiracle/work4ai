<!-- source: DeepWiki mcp.deepwiki.com · repo ikostrikov/pytorch-a2c-ppo-acktr-gail · page 2 Training System · fetched 2026-12-07 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [a2c_ppo_acktr/storage.py](a2c_ppo_acktr/storage.py)
- [main.py](main.py)

</details>



## Purpose and Scope

The Training System is the core component of the PyTorch A2C/PPO/ACKTR/GAIL implementation that orchestrates the reinforcement learning process. This document explains the primary training loop structure, experience collection mechanisms, and how different components interact during training. For information about specific reinforcement learning algorithms, see [Reinforcement Learning Algorithms](#5).

The training system is responsible for:
1. Setting up environments and agents
2. Collecting experiences through environment interaction
3. Computing returns and advantages
4. Updating policy networks based on collected data
5. Integrating optional components like GAIL for imitation learning

## Training Process Overview

The training system follows a standard actor-critic reinforcement learning approach where agents interact with environments to collect experiences, then use these experiences to improve their policies.

```mermaid
flowchart TD
    subgraph "Training Loop"
        direction TB
        A["Initialize Environment and Policy"] --> B["Collect Experiences"]
        B --> C["Compute Returns"]
        C --> D["Update Policy"]
        D --> E["After Update Operations"]
        E --> B
    end
    
    subgraph "Experience Collection"
        direction TB
        F["Sample Actions from Policy"] --> G["Execute Actions in Environment"]
        G --> H["Store Results in RolloutStorage"]
    end
    
    subgraph "Policy Update"
        direction TB
        I["Process Collected Experiences"] --> J["Update Policy Parameters"]
    end
    
    A -.-> Init["main(): Initialize components"]
    B -.-> Collect["RolloutStorage: Store trajectories"]
    C -.-> Compute["compute_returns(): Calculate advantages"]
    D -.-> Update["agent.update(): Optimize policy"]
    E -.-> Reset["after_update(): Reset storage"]
```

Sources: [main.py:23-196](), [a2c_ppo_acktr/storage.py:9-64]()

## Training Loop Architecture

The training system is constructed as a loop that iteratively collects experiences and updates policies. Below is a detailed look at the components and their interactions:

```mermaid
flowchart TB
    subgraph "Training System Components"
        direction TB
        Args["get_args()"] --> Main["main()"]
        Main --> Envs["make_vec_envs()"]
        Main --> ActorCritic["Policy(observation_space, action_space)"]
        Main --> Agent["algo.A2C_ACKTR()/PPO()"]
        Main --> Storage["RolloutStorage"]
        Main --> |"Optional"| GAIL["gail.Discriminator()"]
        
        Storage --> ExperienceLoop["Experience Collection Loop"]
        ExperienceLoop --> ActorCritic
        ActorCritic --> |"act()"| Actions["Actions"]
        Actions --> Envs
        Envs --> |"step()"| Observations["Observations, Rewards, Dones"]
        Observations --> Storage
        
        Storage --> Returns["compute_returns()"]
        Returns --> Agent
        Agent --> |"update()"| ActorCritic
        
        GAIL --> |"Optional reward modification"| Storage
    end
```

Sources: [main.py:23-104](), [main.py:105-162]()

## Experience Collection

The experience collection process is a critical part of the training system, where the agent interacts with the environment and gathers data for learning.

### RolloutStorage System

The `RolloutStorage` class is the central data structure that manages experience collection. It stores:

- Observations
- Actions and action log probabilities
- Recurrent hidden states (if using recurrent policies)
- Value predictions
- Rewards
- Masks (for episode termination)
- Returns (computed advantages)

```mermaid
classDiagram
    class RolloutStorage {
        +obs
        +recurrent_hidden_states
        +rewards
        +value_preds
        +returns
        +action_log_probs
        +actions
        +masks
        +bad_masks
        +step
        +num_steps
        +insert()
        +after_update()
        +compute_returns()
        +feed_forward_generator()
        +recurrent_generator()
    }
```

Sources: [a2c_ppo_acktr/storage.py:9-33]()

### Experience Collection Process

The experience collection process follows these steps during each training iteration:

1. Sample actions from the current policy
2. Execute actions in the environment
3. Store transitions (state, action, reward, next state) in the RolloutStorage
4. Track episode rewards for logging

The code structure for experience collection is as follows:

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Actor as "actor_critic"
    participant Env as "envs"
    participant Storage as "rollouts"
    
    loop for step in range(num_steps)
        Main->>Actor: act(obs, hidden_states, masks)
        Actor-->>Main: value, action, action_log_prob, hidden_states
        Main->>Env: step(action)
        Env-->>Main: obs, reward, done, infos
        Main->>Storage: insert(obs, hidden_states, action, action_log_prob, value, reward, masks, bad_masks)
    end
    
    Main->>Actor: get_value(final_obs)
    Actor-->>Main: next_value
    Main->>Storage: compute_returns(next_value, use_gae, gamma, gae_lambda, use_proper_time_limits)
```

Sources: [main.py:113-134](), [main.py:136-158]()

## Return Computation

The `compute_returns` method in `RolloutStorage` calculates returns and advantages from collected experiences. This is a critical step before policy updates.

Two methods are supported:
1. **Generalized Advantage Estimation (GAE)**: Provides a trade-off between bias and variance in advantage estimation
2. **Simple discounted returns**: Traditional approach using discounted rewards

The system also handles proper time limits by distinguishing between true terminal states and artificial terminations due to episode time limits.

```mermaid
flowchart TD
    Start["compute_returns()"] --> GAE{"use_gae?"}
    
    GAE -->|"Yes"| GAECalc["Calculate GAE"]
    GAE -->|"No"| SimpleCalc["Calculate Simple Returns"]
    
    GAECalc --> TimeLimits{"use_proper_time_limits?"}
    SimpleCalc --> TimeLimits
    
    TimeLimits -->|"Yes"| AdjustReturns["Adjust returns for artificial terminations"]
    TimeLimits -->|"No"| StandardReturns["Standard return calculation"]
```

Sources: [a2c_ppo_acktr/storage.py:66-105]()

## Policy Update Process

After collecting experiences and computing returns, the training system updates the policy network. The update process varies slightly depending on the algorithm (A2C, PPO, or ACKTR).

### Batch Generation

The `RolloutStorage` provides two methods for generating training batches:
- `feed_forward_generator`: For standard feed-forward networks
- `recurrent_generator`: For recurrent policies

These methods prepare mini-batches of experiences for efficient training, handling different network architectures appropriately.

| Generator | Purpose | When Used |
|-----------|---------|-----------|
| `feed_forward_generator` | Creates randomized mini-batches by flattening and shuffling experiences | Used with standard feed-forward policies |
| `recurrent_generator` | Creates mini-batches that preserve sequential information | Used with recurrent policies (LSTM, GRU) |

Sources: [a2c_ppo_acktr/storage.py:107-202]()

### Update Flow

The policy update process follows these steps:

1. Generate batches of experiences from the RolloutStorage
2. Feed the batches to the respective algorithm's update method
3. Optimize the policy and value networks
4. Reset the RolloutStorage for the next iteration

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Storage as "rollouts"
    participant Agent as "agent (A2C/PPO/ACKTR)"
    participant Policy as "actor_critic"
    
    Main->>Storage: compute_returns()
    Main->>Agent: update(rollouts)
    
    activate Agent
    Agent->>Storage: feed_forward_generator()/recurrent_generator()
    loop for each mini-batch
        Storage-->>Agent: batch data
        Agent->>Policy: evaluate_actions()
        Policy-->>Agent: action_log_probs, values, entropy
        Agent->>Agent: compute losses and update parameters
    end
    deactivate Agent
    
    Agent-->>Main: value_loss, action_loss, dist_entropy
    Main->>Storage: after_update()
```

Sources: [main.py:160-162]()

## GAIL Integration (Optional)

When GAIL (Generative Adversarial Imitation Learning) is enabled, the training system incorporates additional components for imitation learning:

1. Expert dataset loading from demonstrations
2. Discriminator network to distinguish agent behavior from expert behavior
3. Reward modification based on the discriminator's output

```mermaid
flowchart TD
    subgraph "GAIL Components"
        ExpertData["ExpertDataset: Expert Demonstrations"] --> Loader["DataLoader"]
        Loader --> Discriminator["Discriminator Network"]
        Discriminator --> RewardMod["Reward Modification"]
        RewardMod --> Rollouts["RolloutStorage.rewards"]
    end
    
    subgraph "Training Loop with GAIL"
        CollectExp["Collect Experiences"] --> UpdateDisc["Update Discriminator"]
        UpdateDisc --> ModRewards["Modify Rewards"]
        ModRewards --> ComputeReturns["Compute Returns"]
        ComputeReturns --> UpdatePolicy["Update Policy"]
        UpdatePolicy --> CollectExp
    end
```

Sources: [main.py:74-90](), [main.py:141-155]()

## Logging and Evaluation

The training system includes facilities for tracking progress and evaluating performance:

1. Regular logging of training statistics (rewards, update count, FPS)
2. Periodic policy evaluation in separate environments
3. Model saving at specified intervals

These components help monitor training progress and maintain the best models.

Sources: [main.py:165-194]()

## Complete Training Flow

The overall training flow combines all the components described above into a cohesive system:

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Env as "Environments"
    participant Policy as "actor_critic"
    participant Storage as "rollouts"
    participant Agent as "RL Algorithm"
    participant GAIL as "GAIL (Optional)"
    participant Eval as "Evaluation"
    
    Main->>Env: make_vec_envs()
    Main->>Policy: initialize
    Main->>Storage: initialize
    Main->>Agent: initialize
    
    opt GAIL enabled
        Main->>GAIL: initialize
    end
    
    loop for j in range(num_updates)
        opt linear_lr_decay
            Main->>Agent: update_linear_schedule()
        end
        
        loop for step in range(num_steps)
            Main->>Policy: act()
            Policy-->>Main: actions
            Main->>Env: step(actions)
            Env-->>Main: obs, rewards, dones, infos
            Main->>Storage: insert(data)
        end
        
        Main->>Policy: get_value(final_obs)
        Policy-->>Main: next_value
        
        opt GAIL enabled
            Main->>GAIL: update(expert_data, rollouts)
            Main->>GAIL: predict_reward(rollouts)
            GAIL-->>Storage: modified rewards
        end
        
        Main->>Storage: compute_returns(next_value)
        Main->>Agent: update(rollouts)
        Agent-->>Policy: parameter updates
        Main->>Storage: after_update()
        
        opt save_interval
            Main->>Main: save model
        end
        
        opt log_interval
            Main->>Main: log progress
        end
        
        opt eval_interval
            Main->>Eval: evaluate()
            Eval-->>Main: evaluation results
        end
    end
```

Sources: [main.py:105-194]()

## Key Configuration Parameters

The training system behavior can be customized through various parameters:

| Parameter | Description | Impact on Training |
|-----------|-------------|-------------------|
| `num_steps` | Number of steps to run per update | Controls the trade-off between learning frequency and data efficiency |
| `num_processes` | Number of parallel environments | Affects experience collection speed and diversity |
| `gamma` | Discount factor | Controls the importance of future rewards |
| `use_gae` | Whether to use Generalized Advantage Estimation | Affects the bias-variance trade-off in advantage estimation |
| `gae_lambda` | GAE parameter | Controls the bias-variance trade-off when using GAE |
| `use_proper_time_limits` | Handle environment time limits properly | Prevents treating time limit terminations as true episode endings |
| `use_linear_lr_decay` | Decay learning rate linearly | Helps stabilize learning in later stages |
| `algo` | Algorithm to use (a2c, ppo, acktr) | Determines the policy update mechanism |
| `gail` | Whether to use GAIL | Enables imitation learning mode |

Sources: [main.py:24](), [main.py:103-111]()

---

