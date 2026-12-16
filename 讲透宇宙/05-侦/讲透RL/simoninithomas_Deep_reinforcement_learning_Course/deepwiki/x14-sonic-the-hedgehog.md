<!-- source: DeepWiki mcp.deepwiki.com · repo simoninithomas/Deep_reinforcement_learning_Course · extra page Sonic the Hedgehog · fetched 2026-12-07 -->

# Sonic the Hedgehog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb](A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb)
- [A2C with Sonic the Hedgehog/agent.py](A2C with Sonic the Hedgehog/agent.py)
- [A2C with Sonic the Hedgehog/architecture.py](A2C with Sonic the Hedgehog/architecture.py)
- [PPO with Sonic the Hedgehog/How works Sonic PPO.ipynb](PPO with Sonic the Hedgehog/How works Sonic PPO.ipynb)
- [PPO with Sonic the Hedgehog/agent.py](PPO with Sonic the Hedgehog/agent.py)
- [PPO with Sonic the Hedgehog/architecture.py](PPO with Sonic the Hedgehog/architecture.py)
- [PPO with Sonic the Hedgehog/play.py](PPO with Sonic the Hedgehog/play.py)
- [PPO with Sonic the Hedgehog/readme.md](PPO with Sonic the Hedgehog/readme.md)
- [PPO with Sonic the Hedgehog/sonic_env.py](PPO with Sonic the Hedgehog/sonic_env.py)
- [PPO with Sonic the Hedgehog/test.py](PPO with Sonic the Hedgehog/test.py)
- [PPO with Sonic the Hedgehog/utilities.py](PPO with Sonic the Hedgehog/utilities.py)

</details>



## Overview

This page documents the implementation of Sonic the Hedgehog as a reinforcement learning environment within the Deep Reinforcement Learning Course repository. It covers how the Sonic games are configured, preprocessed, and integrated with reinforcement learning algorithms, specifically A2C (Advantage Actor-Critic) and PPO (Proximal Policy Optimization).

For information about the reinforcement learning algorithms themselves, see [Policy Gradient Methods](#2), [Advantage Actor-Critic (A2C)](#2.2), and [Proximal Policy Optimization (PPO)](#2.3).

## Environment Setup

### Game Acquisition and Installation

Before using the Sonic environments, you must:

1. Purchase the games legally on Steam:
   - Sonic the Hedgehog (original)
   - Sonic the Hedgehog 2
   - Sonic 3 & Knuckles

2. Follow the Quickstart guide on the OpenAI Retro Contest website to set up the environment properly.

Sources:
- [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb:96-100]()
- [PPO with Sonic the Hedgehog/How works Sonic PPO.ipynb:103-111]()

### Environment Preprocessing

The raw Sonic game environment is wrapped with several preprocessing layers to make it suitable for reinforcement learning:

```mermaid
flowchart TB
    subgraph "Environment Preprocessing"
        Raw["Raw Sonic Environment"]
        AD["ActionsDiscretizer - Limit action space"]
        RS["RewardScaler - Scale rewards to reasonable range"]
        PF["PreprocessFrame - Convert to grayscale & resize to 96x96"]
        FS["FrameStack - Stack 4 frames for temporal information"]
        AB["AllowBacktracking - Prevent discouraging exploration"]
        
        Raw --> AD
        AD --> RS
        RS --> PF
        PF --> FS
        FS --> AB
        
        classDef wrapper fill:#f9f9f9,stroke:#333,stroke-width:1px
        class AD,RS,PF,FS,AB wrapper
    end
```

Sources:
- [PPO with Sonic the Hedgehog/sonic_env.py:20-151]()
- [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb:114-138]()

#### Frame Preprocessing

The `PreprocessFrame` wrapper performs these operations:
1. Converts RGB frames to grayscale
2. Resizes frames to 96x96 pixels
3. Adds a channel dimension to make 96x96x1 arrays

#### Action Space Discretization

The `ActionsDiscretizer` wrapper limits the possible actions to 7 discrete options:
- LEFT
- RIGHT
- LEFT + DOWN
- RIGHT + DOWN
- DOWN
- DOWN + B
- B

The wrapper translates these high-level actions into the appropriate button combinations on the Sonic controller.

#### Reward Processing

Two important reward modifications are made:
1. `RewardScaler`: Scales rewards by multiplying by 0.01 to bring them to a reasonable range for the algorithms
2. `AllowBacktracking`: Uses deltas in max(X) as the reward, rather than absolute position changes, to allow exploration

Sources:
- [PPO with Sonic the Hedgehog/sonic_env.py:44-109]()

### Available Game Levels

The repository uses multiple levels from three different Sonic games to help the agent generalize:

| Index | Game | Level |
|-------|------|-------|
| 0 | Sonic the Hedgehog 2 | Emerald Hill Zone Act 1 |
| 1 | Sonic the Hedgehog 2 | Chemical Plant Zone Act 2 |
| 2 | Sonic the Hedgehog 2 | Chemical Plant Zone Act 1 |
| 3 | Sonic the Hedgehog 2 | Metropolis Zone Act 1 |
| 4 | Sonic the Hedgehog 2 | Metropolis Zone Act 2 |
| 5 | Sonic the Hedgehog 2 | Oil Ocean Zone Act 1 |
| 6 | Sonic the Hedgehog 2 | Oil Ocean Zone Act 2 |
| 7 | Sonic and Knuckles 3 | Lava Reef Zone Act 2 |
| 8 | Sonic and Knuckles 3 | Carnival Night Zone Act 2 |
| 9 | Sonic and Knuckles 3 | Carnival Night Zone Act 1 |
| 10 | Sonic and Knuckles 3 | Mushroom Hill Zone Act 2 |
| 11 | Sonic and Knuckles 3 | Mushroom Hill Zone Act 1 |
| 12 | Sonic and Knuckles 3 | Angel Island Zone Act 1 |

Sources:
- [PPO with Sonic the Hedgehog/sonic_env.py:116-130]()
- [PPO with Sonic the Hedgehog/play.py:27-39]()

## Neural Network Architecture

Both A2C and PPO implementations use similar convolutional neural network architectures to process the Sonic game frames.

```mermaid
flowchart TD
    subgraph "Neural Network Architecture"
        Input["Input: 96x96x4\n(4 stacked grayscale frames)"]
        Conv1["Conv1: 32 filters, 8x8 kernel, stride 4"]
        Conv2["Conv2: 64 filters, 4x4 kernel, stride 2"]
        Conv3["Conv3: 64 filters, 3x3 kernel, stride 1"]
        Flatten["Flatten"]
        FC["Fully Connected: 512 units"]
        
        PolicyHead["Policy Output: Action Probabilities"]
        ValueHead["Value Output: State Value V(s)"]
        
        Input --> Conv1
        Conv1 --> Conv2
        Conv2 --> Conv3
        Conv3 --> Flatten
        Flatten --> FC
        FC --> PolicyHead
        FC --> ValueHead
    end
```

The architecture features:
- Three convolutional layers to extract spatial features from the game frames
- A common fully connected layer (512 units)
- A policy head that outputs action probabilities
- A value head that estimates the state value function V(s)

The temporal aspect of the game is handled by stacking 4 consecutive frames rather than using recurrent networks (LSTM).

Sources:
- [PPO with Sonic the Hedgehog/architecture.py:8-69]()
- [A2C with Sonic the Hedgehog/architecture.py:8-69]()

## Algorithm Integration

### A2C with Sonic

The Advantage Actor-Critic (A2C) implementation with Sonic follows this high-level process:

```mermaid
flowchart LR
    subgraph "A2C Training Process"
        Env["Sonic Environments\n(13 different levels)"]
        Step["step_model\n(Sampling)"]
        Train["train_model\n(Learning)"]
        Runner["Runner\nCollects experience batches"]
        
        Env -->|"Observations (stacked frames)"| Runner
        Runner -->|"Sampled actions"| Env
        Runner -->|"Experience batches\n(obs, actions, rewards, values)"| Train
        Step -->|"Policy & value estimates"| Runner
        Train -->|"Update weights"| Step
    end
```

Key components:
- `step_model`: Used for sampling actions during experience collection
- `train_model`: Used for training on collected experiences
- `Runner`: Collects batches of experiences from multiple environments
- Advantage calculation using Generalized Advantage Estimation (GAE)

Sources:
- [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb:204-238]()

### PPO with Sonic

The Proximal Policy Optimization (PPO) implementation builds on the A2C framework with additional mechanisms to stabilize training:

```mermaid
flowchart TD
    subgraph "PPO Architecture and Training"
        Obs["Observations\n(4 stacked frames)"]
        Policy["Policy Network\n(CNN + FC layers)"]
        Value["Value Network\n(Shares CNN layers)"]
        Actions["Action Sampling"]
        OldPolicy["Old Policy\n(For ratio calculation)"]
        
        AdvCalc["Advantage Calculation\n(GAE)"]
        PolicyLoss["PPO Clipped Policy Loss"]
        ValueLoss["Value Function Loss"]
        EntropyLoss["Entropy Bonus"]
        
        Obs --> Policy
        Obs --> Value
        Policy --> Actions
        Value --> AdvCalc
        Policy --> PolicyLoss
        OldPolicy --> PolicyLoss
        Value --> ValueLoss
        Policy --> EntropyLoss
        
        PolicyLoss & ValueLoss & EntropyLoss -->|"Combined loss"| Update["Parameter Updates"]
        Update --> Policy
        Update --> Value
        Policy -.->|"Copy periodically"| OldPolicy
    end
```

PPO additions compared to A2C:
- Maintains an "old policy" to calculate the probability ratio for the clipped objective
- Uses clipping to limit policy updates, preventing too large changes
- Implements a dynamic learning rate and clip range
- More frequent updates with smaller batch sizes

Sources:
- [PPO with Sonic the Hedgehog/How works Sonic PPO.ipynb:199-215]()
- [PPO with Sonic the Hedgehog/agent.py:25-49]()

## Training Configuration

Both algorithms are trained with similar hyperparameters but with algorithm-specific differences:

| Parameter | A2C Value | PPO Value | Description |
|-----------|----------|-----------|-------------|
| `nsteps` | 2048 | 2048 | Steps per environment before update |
| `total_timesteps` | 10000000 | 10000000 | Total training steps |
| `gamma` | 0.99 | 0.99 | Discount factor |
| `lam` | 0.95 | 0.95 | GAE lambda parameter |
| `vf_coef` | 0.5 | 0.5 | Value function loss coefficient |
| `ent_coef` | 0.01 | 0.01 | Entropy bonus coefficient |
| `lr` | 2e-4 | 2e-4 (dynamic) | Learning rate |
| `cliprange` | N/A | 0.1 (dynamic) | PPO clipping parameter |
| `max_grad_norm` | 0.5 | 0.5 | Gradient clipping |

The training process uses multiple environments (13 different Sonic levels) simultaneously to improve generalization and prevent overfitting.

Sources:
- [A2C with Sonic the Hedgehog/agent.py:25-36]()
- [PPO with Sonic the Hedgehog/agent.py:25-49]()

## Using Trained Models

### Playing With Trained Agents

The repository provides functionality to watch trained agents play:

1. To watch a trained agent play, use the `play.py` script:
   ```
   python play.py
   ```

2. To modify which level the agent plays:
   - Edit the environment in `play.py` by changing the environment index in `DummyVecEnv([env.make_train_X])` 
   - X is an integer from 0-12 corresponding to different Sonic levels

Sources:
- [PPO with Sonic the Hedgehog/play.py:15-46]()
- [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb:74-82]()

### Testing in New Environments

For evaluating generalization to unseen levels:

1. The `test.py` script can be used to test agents on new environments
2. The `make_test()` function in `sonic_env.py` creates a test environment with the same preprocessing as training environments

Sources:
- [PPO with Sonic the Hedgehog/test.py:15-48]()
- [PPO with Sonic the Hedgehog/sonic_env.py:156-196]()

## Performance Monitoring

The implementation tracks an important metric called "explained variance":

```
ev = 1 - Variance[y - ypredicted] / Variance[y]
```

This measures how well the value function predicts returns:
- ev = 0: Prediction is no better than predicting the mean
- ev < 0: Prediction is worse than predicting the mean
- ev = 1: Perfect prediction

The goal during training is for this value to approach 1, indicating that the value function is accurately predicting returns.

Sources:
- [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb:228-239]()
- [PPO with Sonic the Hedgehog/How works Sonic PPO.ipynb:246-256]()

---

