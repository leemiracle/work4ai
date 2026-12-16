<!-- source: DeepWiki mcp.deepwiki.com · repo nikhilbarhate99/PPO-PyTorch · page 3 Training Guide · fetched 2026-12-07 -->

# Training Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PPO.py](PPO.py)
- [train.py](train.py)

</details>



## Purpose and Scope

This guide provides detailed instructions for training PPO (Proximal Policy Optimization) agents using the `train.py` script in the PPO-PyTorch repository. It covers environment configuration, hyperparameter settings, the training workflow, monitoring progress, and managing trained models. For testing trained agents, please refer to [Testing Guide](#4).

Sources: [train.py:14-254]()

## Training Workflow Overview

The training process follows a specific workflow from initialization to completion. Understanding this workflow is essential for effectively training PPO agents.

```mermaid
flowchart TD
    A["Initialize Environment"] --> B["Create PPO Agent"]
    B --> C["Begin Training Loop"]
    C --> D["Reset Environment"]
    D --> E["Episode Loop"]
    E --> F["Select Action"]
    F --> G["Step Environment"]
    G --> H["Store Experience"]
    H --> I["Episode Complete?"]
    I -->|"No"| F
    I -->|"Yes"| J["Update Episode Stats"]
    J --> K["Max Timesteps Reached?"]
    K -->|"No"| D
    K -->|"Yes"| L["End Training"]
    
    %% Policy Update
    H --> M{"Update Timestep\nReached?"}
    M -->|"Yes"| N["Update Policy"]
    N --> I
    M -->|"No"| I
    
    %% Action STD Decay
    H --> O{"Action STD Decay\nFreq Reached?"}
    O -->|"Yes"| P["Decay Action STD"]
    P --> I
    O -->|"No"| I
    
    %% Save Model
    H --> Q{"Save Model Freq\nReached?"}
    Q -->|"Yes"| R["Save Model Checkpoint"]
    R --> I
    Q -->|"No"| I
```

Sources: [train.py:142-249](), [PPO.py:175-198](), [PPO.py:200-251]()

## Environment Configuration

The first step in training is to configure the environment in which the agent will learn.

### Setting Up the Environment

```python
env_name = "RoboschoolWalker2d-v1"
has_continuous_action_space = True  # continuous action space; else discrete
```

This code initializes the environment and specifies whether it has a continuous or discrete action space. The repository supports various Gym and Roboschool environments.

Sources: [train.py:18-21]()

### Understanding Action Spaces

The repository handles both continuous and discrete action spaces:

| Action Space Type | Description | Configuration |
|-------------------|-------------|---------------|
| Continuous | Actions represented as real values within a range | `has_continuous_action_space = True` |
| Discrete | Actions represented as integers from a fixed set | `has_continuous_action_space = False` |

Sources: [train.py:19-21](), [PPO.py:38-65]()

## Hyperparameter Configuration

Proper hyperparameter configuration is crucial for successful training. The hyperparameters can be grouped into several categories:

```mermaid
classDiagram
    class TrainingHyperparameters {
        max_ep_len
        max_training_timesteps
        update_timestep
        save_model_freq
        print_freq
        log_freq
    }
    
    class PPOHyperparameters {
        K_epochs
        eps_clip
        gamma
        lr_actor
        lr_critic
    }
    
    class ActionSpaceHyperparameters {
        has_continuous_action_space
        action_std
        action_std_decay_rate
        min_action_std
        action_std_decay_freq
    }
    
    class RandomSeed {
        random_seed
    }
```

Sources: [train.py:18-48]()

### Core Training Hyperparameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `max_ep_len` | Maximum timesteps in one episode | 1000 |
| `max_training_timesteps` | Total training timesteps | 3e6 |
| `update_timestep` | Policy update frequency (timesteps) | max_ep_len * 4 |
| `print_freq` | Frequency to print avg reward | max_ep_len * 10 |
| `log_freq` | Frequency to log avg reward | max_ep_len * 2 |
| `save_model_freq` | Frequency to save model | 1e5 |

Sources: [train.py:23-28](), [train.py:39-40]()

### PPO Algorithm Hyperparameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `K_epochs` | Number of epochs to update policy | 80 |
| `eps_clip` | Clip parameter for PPO | 0.2 |
| `gamma` | Discount factor | 0.99 |
| `lr_actor` | Learning rate for actor network | 0.0003 |
| `lr_critic` | Learning rate for critic network | 0.001 |

Sources: [train.py:39-46]()

### Continuous Action Space Hyperparameters

For environments with continuous action spaces, the following hyperparameters control the exploration-exploitation balance:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `action_std` | Initial standard deviation for action distribution | 0.6 |
| `action_std_decay_rate` | Rate at which to decay action_std | 0.05 |
| `min_action_std` | Minimum value for action_std | 0.1 |
| `action_std_decay_freq` | Frequency to decay action_std (timesteps) | 2.5e5 |

Sources: [train.py:30-33]()

## Training Process

The training process consists of several key components that work together to train the PPO agent.

### Data Flow During Training

```mermaid
flowchart LR
    A["Environment"] -->|"States\nRewards\nDone signals"| B["PPO Agent"]
    B -->|"Actions"| A
    
    B -->|"Experiences"| C["RolloutBuffer"]
    C -->|"Batches for\nPolicy Update"| B
    
    B -->|"Model\nCheckpoints"| D[("PPO_preTrained/")]
    B -->|"Training\nMetrics"| E[("PPO_logs/")]
    
    subgraph "PPO Agent Components"
        F["policy_old\n(ActorCritic)"]
        G["policy\n(ActorCritic)"]
        H["Optimizer"]
    end
```

Sources: [train.py:168-238](), [PPO.py:124-146]()

### Initialization

```python
# initialize a PPO agent
ppo_agent = PPO(state_dim, action_dim, lr_actor, lr_critic, gamma, K_epochs, 
                eps_clip, has_continuous_action_space, action_std)
```

The PPO agent is initialized with the state and action dimensions determined from the environment, along with the hyperparameters specified earlier.

Sources: [train.py:144-145]()

### Training Loop

The main training loop runs until the maximum number of timesteps is reached:

1. Reset environment to get initial state
2. For each timestep in the episode:
   - Select action using current policy
   - Take action in environment
   - Store experience (state, action, reward, terminal flag)
   - Perform policy update if update frequency is reached
   - Decay action standard deviation if decay frequency is reached (continuous action space only)
   - Log/print progress if log/print frequency is reached
   - Save model if save frequency is reached
3. Update running statistics for episode reward
4. Start next episode

Sources: [train.py:168-238]()

### Policy Update

The policy update is the core of the PPO algorithm:

```python
# update PPO agent
if time_step % update_timestep == 0:
    ppo_agent.update()
```

The `update()` method in the PPO class:
1. Calculates discounted returns
2. Normalizes rewards
3. Computes advantages
4. Performs multiple epochs of policy optimization
5. Copies new policy weights to old policy
6. Clears the experience buffer

Sources: [train.py:186-188](), [PPO.py:200-251]()

### Action Standard Deviation Decay

For continuous action spaces, the standard deviation of the action distribution is decayed over time to reduce exploration:

```python
# if continuous action space; then decay action std of output action distribution
if has_continuous_action_space and time_step % action_std_decay_freq == 0:
    ppo_agent.decay_action_std(action_std_decay_rate, min_action_std)
```

Sources: [train.py:190-192](), [PPO.py:159-173]()

## Monitoring Training Progress

The training script provides several ways to monitor progress.

### Console Output

```
Episode : 42     Timestep : 10000     Average Reward : 156.78
```

The average reward for the most recent episodes is printed to the console every `print_freq` timesteps.

Sources: [train.py:207-217]()

### Logging to File

```python
log_f.write('{},{},{}\n'.format(i_episode, time_step, log_avg_reward))
```

Training metrics (episode, timestep, average reward) are logged to a CSV file in the `PPO_logs` directory. These logs can be visualized using the `plot_graph.py` script.

Sources: [train.py:194-205](), [train.py:64-84]()

## Model Saving and Loading

### Saving Models

```python
# save model weights
if time_step % save_model_freq == 0:
    ppo_agent.save(checkpoint_path)
```

Models are saved every `save_model_freq` timesteps to the `PPO_preTrained` directory.

Sources: [train.py:219-226](), [PPO.py:253-254]()

### Checkpoint Organization

```
PPO_preTrained/
└── {env_name}/
    └── PPO_{env_name}_{random_seed}_{run_num}.pth
```

Models are organized by environment name, with filenames indicating the environment, random seed, and run number.

Sources: [train.py:87-100]()

## Training Execution

To start training, simply run the `train.py` script:

```bash
python train.py
```

This will start training with the default hyperparameters. To modify hyperparameters, edit the values in the script before running.

Sources: [train.py:252-254]()

## Tips for Effective Training

1. **Hyperparameter Tuning**: Start with the default hyperparameters and adjust based on your environment's complexity and characteristics.

2. **Action Space Considerations**: 
   - For continuous action spaces, start with a higher `action_std` and decay it gradually.
   - For discrete action spaces, focus on tuning the core PPO hyperparameters.

3. **Training Duration**: More complex environments generally require longer training. Monitor the average reward trend to determine if training should continue.

4. **Resource Management**: PPO training can be computationally intensive. Consider using a GPU if available, especially for complex environments and neural network architectures.

Sources: [train.py:18-48](), [PPO.py:159-173]()

---

