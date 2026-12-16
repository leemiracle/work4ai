<!-- source: DeepWiki mcp.deepwiki.com · repo simoninithomas/Deep_reinforcement_learning_Course · extra page Proximal Policy Optimization (PPO) · fetched 2026-12-07 -->

# Proximal Policy Optimization (PPO)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PPO with Sonic the Hedgehog/How works Sonic PPO.ipynb](PPO with Sonic the Hedgehog/How works Sonic PPO.ipynb)
- [PPO with Sonic the Hedgehog/agent.py](PPO with Sonic the Hedgehog/agent.py)
- [PPO with Sonic the Hedgehog/architecture.py](PPO with Sonic the Hedgehog/architecture.py)
- [PPO with Sonic the Hedgehog/assets/PPO.png](PPO with Sonic the Hedgehog/assets/PPO.png)
- [PPO with Sonic the Hedgehog/model.py](PPO with Sonic the Hedgehog/model.py)
- [PPO with Sonic the Hedgehog/play.py](PPO with Sonic the Hedgehog/play.py)
- [PPO with Sonic the Hedgehog/readme.md](PPO with Sonic the Hedgehog/readme.md)
- [PPO with Sonic the Hedgehog/sonic_env.py](PPO with Sonic the Hedgehog/sonic_env.py)
- [PPO with Sonic the Hedgehog/test.py](PPO with Sonic the Hedgehog/test.py)
- [PPO with Sonic the Hedgehog/utilities.py](PPO with Sonic the Hedgehog/utilities.py)

</details>



This document provides technical documentation for the Proximal Policy Optimization (PPO) implementation in the Deep Reinforcement Learning Course repository. PPO is an advanced policy gradient method that improves training stability through policy clipping while maintaining sample efficiency. This implementation is applied to training agents to play Sonic the Hedgehog 2 and 3.

For information about other policy gradient methods like REINFORCE, see [REINFORCE Monte Carlo Policy Gradients](#2.1) or for Advantage Actor-Critic, see [Advantage Actor-Critic (A2C)](#2.2).

## Algorithm Overview

PPO addresses the challenge of determining the optimal step size when updating policies in reinforcement learning. It does this by clipping the policy ratio to prevent excessively large policy updates, which helps maintain training stability.

```mermaid
flowchart TD
    subgraph "PPO Algorithm"
        Init["Initialize parameters θ"]
        Collect["Collect trajectories using current policy πθ"]
        Compute["Compute advantage estimates Â"]
        Update["Update policy by maximizing clipped objective"]
        Repeat["Repeat until convergence"]
        
        Init --> Collect
        Collect --> Compute
        Compute --> Update
        Update --> Repeat
        Repeat --> Collect
    end
    
    subgraph "Clipped Objective Function"
        Standard["Standard objective: 
        ratio * advantage"]
        Clipped["Clipped objective: 
        clip(ratio, 1-ε, 1+ε) * advantage"]
        Final["Final objective: 
        min(standard, clipped)"]
        
        Standard --> Final
        Clipped --> Final
    end
```

Sources: [PPO with Sonic the Hedgehog/model.py:95-121](), [PPO with Sonic the Hedgehog/How works Sonic PPO.ipynb:7-22]()

## Implementation Architecture

The PPO implementation consists of several key components that work together to train an agent. The architecture follows an actor-critic design pattern where the policy (actor) and value function (critic) share common network layers.

```mermaid
flowchart TD
    subgraph "Neural Network Architecture"
        Input["Input: Game Frames"]
        Conv1["Conv2D: 32 filters, 8x8, stride 4"]
        Conv2["Conv2D: 64 filters, 4x4, stride 2"]
        Conv3["Conv2D: 64 filters, 3x3, stride 1"]
        FC["Fully Connected: 512 units"]
        PolicyHead["Policy Head: Action Probabilities"]
        ValueHead["Value Head: State-Value V(s)"]
        
        Input --> Conv1
        Conv1 --> Conv2
        Conv2 --> Conv3
        Conv3 --> FC
        FC --> PolicyHead
        FC --> ValueHead
    end
    
    subgraph "Code Components"
        Architecture["architecture.py: 
        PPOPolicy class"]
        Model["model.py:
        Model & Runner classes"]
        Environment["sonic_env.py:
        Environment wrappers"]
        Agent["agent.py:
        Training entry point"]
        
        Architecture <--> Model
        Model <--> Environment
        Model <--> Agent
    end
```

Sources: [PPO with Sonic the Hedgehog/architecture.py:25-99](), [PPO with Sonic the Hedgehog/How works Sonic PPO.ipynb:156-187]()

### PPOPolicy Class

The `PPOPolicy` class in [architecture.py]() defines the neural network architecture:

- Input: Game frames (96x96x4)
- Normalization: Scales pixel values to [0,1]
- Three convolutional layers for spatial feature extraction
- A fully connected layer with 512 units
- Separate heads for policy (action distribution) and value function

The architecture is shared between the step model (used for sampling actions) and the train model (used for updating the policy).

Sources: [PPO with Sonic the Hedgehog/architecture.py:28-99]()

### Model Class

The `Model` class in [model.py]() encapsulates the PPO algorithm:

1. Creates the step model and train model using the policy architecture
2. Defines the loss function:
   - Policy loss with clipping to limit policy changes
   - Value function loss with clipping
   - Entropy bonus to encourage exploration
3. Sets up optimization with RMSProp and gradient clipping
4. Provides methods for training, saving, and loading the model

Sources: [PPO with Sonic the Hedgehog/model.py:27-199]()

## Training Process

The training process alternates between data collection and policy updates, following the PPO algorithm.

```mermaid
flowchart TD
    subgraph "PPO Training Loop"
        InitEnv["Initialize environments (13 Sonic levels)"]
        CreateModel["Create step_model & train_model"]
        CollectData["Collect mini-batch of experiences (Runner)"]
        ComputeReturns["Compute returns & advantages (GAE)"]
        UpdatePolicy["Update policy & value function (multiple epochs)"]
        SaveModel["Save model checkpoint"]
        Repeat["Repeat until max timesteps"]
        
        InitEnv --> CreateModel
        CreateModel --> CollectData
        CollectData --> ComputeReturns
        ComputeReturns --> UpdatePolicy
        UpdatePolicy --> SaveModel
        SaveModel --> Repeat
        Repeat -->|"If not done"| CollectData
    end
    
    subgraph "Runner Data Collection"
        Observe["Get observations from environments"]
        ActionSample["Sample actions from current policy"]
        TakeActions["Take actions in environments"]
        RecordData["Record states, actions, rewards, etc."]
        CalculateAdvantage["Calculate advantages using GAE"]
        
        Observe --> ActionSample
        ActionSample --> TakeActions
        TakeActions --> RecordData
        RecordData --> CalculateAdvantage
    end
```

Sources: [PPO with Sonic the Hedgehog/model.py:202-303](), [PPO with Sonic the Hedgehog/model.py:320-454]()

### Runner Class

The `Runner` class in [model.py]() is responsible for collecting experience batches:

1. Takes steps in multiple environments in parallel using the current policy
2. Records observations, actions, rewards, values, and done flags
3. Calculates returns and advantages using Generalized Advantage Estimation (GAE)
4. Returns processed batches for training

Sources: [PPO with Sonic the Hedgehog/model.py:202-303]()

### Training Updates

The `learn` function in [model.py]() orchestrates the training process:

1. Creates the model and runner
2. For each update iteration:
   - Collects a batch of experiences
   - Performs multiple optimization epochs on the collected data
   - Randomly shuffles and splits data into mini-batches
   - Updates the policy and value function
   - Logs metrics and saves model checkpoints
   - Evaluates the agent on test levels

Key hyperparameters used in the implementation:

| Parameter | Value | Description |
|-----------|-------|-------------|
| nsteps | 2048 | Steps per environment |
| total_timesteps | 10,000,000 | Total timesteps for training |
| gamma | 0.99 | Discount factor |
| lam | 0.95 | GAE lambda parameter |
| vf_coef | 0.5 | Value function loss coefficient |
| ent_coef | 0.01 | Entropy bonus coefficient |
| lr | 2e-4 | Learning rate |
| cliprange | 0.1 | PPO clipping parameter |
| max_grad_norm | 0.5 | Gradient clipping threshold |
| noptepochs | 4 | Number of training epochs per update |
| nminibatches | 8 | Number of mini-batches per update |

Sources: [PPO with Sonic the Hedgehog/model.py:320-454](), [PPO with Sonic the Hedgehog/agent.py:24-49]()

## Environment Setup

The implementation uses custom environment wrappers to process Sonic game frames and adapt the action space for reinforcement learning.

```mermaid
flowchart LR
    subgraph "Environment Pipeline"
        RawEnv["Retro Contest Environment"]
        Actions["ActionsDiscretizer"]
        Rewards["RewardScaler"]
        Frames["PreprocessFrame"]
        Stack["FrameStack (4 frames)"]
        Backtrack["AllowBacktracking"]
        
        RawEnv --> Actions
        Actions --> Rewards
        Rewards --> Frames
        Frames --> Stack
        Stack --> Backtrack
    end
    
    subgraph "Sonic Games & Levels"
        SonicLevels["13 Training Levels
        From Sonic 2 & 3"]
        ParallelEnvs["SubprocVecEnv
        (13 parallel environments)"]
        
        SonicLevels --> ParallelEnvs
        ParallelEnvs --> RawEnv
    end
```

Sources: [PPO with Sonic the Hedgehog/sonic_env.py:20-152](), [PPO with Sonic the Hedgehog/How works Sonic PPO.ipynb:118-150]()

### Environment Wrappers

The `sonic_env.py` file defines several wrappers that modify the environment:

1. `PreprocessFrame`: Converts frames to grayscale and resizes to 96x96
2. `ActionsDiscretizer`: Converts continuous action space to discrete actions
3. `RewardScaler`: Scales rewards by a factor of 0.01 for numerical stability
4. `AllowBacktracking`: Modifies rewards to encourage exploration by tracking maximum x-position
5. `FrameStack`: Stacks 4 consecutive frames to capture motion

Training uses a vector of 13 environments (different Sonic levels) to prevent overfitting and encourage generalization.

Sources: [PPO with Sonic the Hedgehog/sonic_env.py:20-152](), [PPO with Sonic the Hedgehog/How works Sonic PPO.ipynb:118-150]()

## Usage

### Training the Agent

To train a new agent, run the `agent.py` script which creates 13 parallel Sonic environments and trains using the PPO algorithm with the specified hyperparameters:

```bash
python agent.py
```

The script saves model checkpoints in the `models/` directory at regular intervals.

Sources: [PPO with Sonic the Hedgehog/agent.py:15-55](), [PPO with Sonic the Hedgehog/How works Sonic PPO.ipynb:74-83]()

### Evaluation

To test the trained agent on a specific level, modify the environment in `play.py` and run:

```bash
python play.py
```

This will load a saved model checkpoint and visualize the agent playing the specified level.

Sources: [PPO with Sonic the Hedgehog/play.py:15-57](), [PPO with Sonic the Hedgehog/How works Sonic PPO.ipynb:74-83]()

## Performance Monitoring

The implementation includes a monitoring system to track training progress:

- Policy loss: Measures how much the policy is changing
- Value loss: Measures how well the value function predicts returns
- Explained variance: Indicates how well the value function explains the observed returns (higher is better)
- Mean test score: Evaluates the agent on test levels to track generalization

These metrics are logged during training and can be used to diagnose issues or optimize hyperparameters.

Sources: [PPO with Sonic the Hedgehog/model.py:422-451]()

---

