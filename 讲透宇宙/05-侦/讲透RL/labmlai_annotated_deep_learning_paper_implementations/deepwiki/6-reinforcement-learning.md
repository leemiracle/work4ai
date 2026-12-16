<!-- source: DeepWiki mcp.deepwiki.com · repo labmlai/annotated_deep_learning_paper_implementations · page 6 Reinforcement Learning · fetched 2026-11-13 -->

# Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/rl/ppo/gae.html](docs/rl/ppo/gae.html)
- [labml_nn/rl/__init__.py](labml_nn/rl/__init__.py)
- [labml_nn/rl/dqn/__init__.py](labml_nn/rl/dqn/__init__.py)
- [labml_nn/rl/dqn/experiment.py](labml_nn/rl/dqn/experiment.py)
- [labml_nn/rl/dqn/model.py](labml_nn/rl/dqn/model.py)
- [labml_nn/rl/dqn/replay_buffer.py](labml_nn/rl/dqn/replay_buffer.py)
- [labml_nn/rl/game.py](labml_nn/rl/game.py)
- [labml_nn/rl/ppo/__init__.py](labml_nn/rl/ppo/__init__.py)
- [labml_nn/rl/ppo/experiment.py](labml_nn/rl/ppo/experiment.py)
- [labml_nn/rl/ppo/gae.py](labml_nn/rl/ppo/gae.py)

</details>



This document provides an overview of the reinforcement learning (RL) implementations in the labml_nn repository. The codebase includes implementations of key RL algorithms: Proximal Policy Optimization (PPO) and Deep Q Networks (DQN), along with supporting components like Generalized Advantage Estimation (GAE) and Prioritized Experience Replay. These implementations are designed to work with Atari games, specifically Breakout.

## Architecture Overview

The RL implementations in this repository are structured around two main algorithms with shared infrastructure for game environments.

```mermaid
flowchart TB
    subgraph "Game Environment"
        Game["Game (Atari Wrapper)"]
        Worker["Worker (Multiprocessing)"]
    end

    subgraph "RL Algorithms"
        subgraph "PPO Implementation"
            ClippedPPOLoss["ClippedPPOLoss"]
            ClippedValueFunctionLoss["ClippedValueFunctionLoss"]
            GAE["Generalized Advantage Estimation"]
            PPO_Trainer["PPO Trainer"]
        end

        subgraph "DQN Implementation"
            QFuncLoss["QFuncLoss (TD Error)"]
            ReplayBuffer["Prioritized Replay Buffer"]
            DuelingNetwork["Dueling Network"]
            DQN_Trainer["DQN Trainer"]
        end
    end

    Game --> Worker
    Worker --> PPO_Trainer
    Worker --> DQN_Trainer
    
    GAE --> PPO_Trainer
    ClippedPPOLoss --> PPO_Trainer
    ClippedValueFunctionLoss --> PPO_Trainer
    
    QFuncLoss --> DQN_Trainer
    ReplayBuffer --> DQN_Trainer
    DuelingNetwork --> DQN_Trainer
```

Sources: [labml_nn/rl/__init__.py](), [labml_nn/rl/ppo/__init__.py](), [labml_nn/rl/dqn/__init__.py](), [labml_nn/rl/game.py]()

## Game Environment

The repository provides a wrapper for Atari games with multiprocessing support, allowing efficient parallel sampling of experiences.

### Game Wrapper

The `Game` class wraps the OpenAI Gym environment for Atari games with several preprocessing steps:

1. Applies the same action for four frames and returns the last frame
2. Converts observation frames to grayscale and scales them to 84×84 pixels
3. Stacks four frames from the last four actions
4. Tracks episode information (total reward, episode length)
5. Resets the environment after each life lost (in games with multiple lives)

```mermaid
flowchart LR
    subgraph "Game Environment"
        direction TB
        reset["reset()"]
        step["step(action)"]
        process["_process_obs(obs)"]
    end

    subgraph "Observation Processing"
        direction TB
        convert["Convert to grayscale"]
        resize["Resize to 84x84"]
        stack["Stack 4 frames"]
        maxpool["Max of last 2 frames"]
    end

    reset --> process
    step --> process
    process --> convert
    convert --> resize
    resize --> maxpool
    maxpool --> stack
```

Sources: [labml_nn/rl/game.py:17-133]()

### Multiprocessing Workers

To sample efficiently, the implementation uses Python's multiprocessing to run multiple game environments in parallel:

1. `Worker` class creates a new process with a pipe connection
2. `worker_process` function runs in the child process and manages the `Game` instance
3. The main process communicates with workers through pipe connections

Sources: [labml_nn/rl/game.py:135-168](), [labml_nn/rl/ppo/experiment.py:134-141](), [labml_nn/rl/dqn/experiment.py:91-102]()

## Proximal Policy Optimization (PPO)

PPO is a policy gradient algorithm that allows for multiple gradient updates per sample while preventing large policy changes.

### Algorithm Components

The PPO implementation consists of these main components:

```mermaid
flowchart TB
    subgraph "PPO Implementation Components"
        GAE["GAE: Generalized Advantage Estimation"]
        PPOLoss["ClippedPPOLoss: Policy Loss"]
        ValueLoss["ClippedValueFunctionLoss"]
        Trainer["Trainer: Training Loop & Sampling"]
        Model["Model: Neural Network Policy & Value Function"]
    end

    subgraph "Data Flow"
        Sample["Sample experiences from environment"]
        Advantages["Calculate advantages with GAE"]
        Train["Train on mini-batches"]
        Update["Update model parameters"]
    end

    Sample --> Advantages
    Advantages --> Train
    Train --> Update
    Update --> Sample

    GAE --> Advantages
    PPOLoss --> Train
    ValueLoss --> Train
    Model --> Sample
    Model --> Train
```

Sources: [labml_nn/rl/ppo/__init__.py](), [labml_nn/rl/ppo/gae.py](), [labml_nn/rl/ppo/experiment.py]()

### Clipped PPO Loss

The core idea of PPO is to limit the policy change in each update using a clipped surrogate objective:

```python
ratio = torch.exp(log_pi - sampled_log_pi)  # New/old policy probability ratio
clipped_ratio = ratio.clamp(min=1.0 - clip, max=1.0 + clip)
policy_reward = torch.min(ratio * advantage, clipped_ratio * advantage)
```

This approach restricts the ratio between the new and old policies to be within `[1-ε, 1+ε]`, preventing destabilizing large policy updates.

Sources: [labml_nn/rl/ppo/__init__.py:140-179]()

### Generalized Advantage Estimation (GAE)

GAE calculates advantages by taking a weighted average of different n-step returns, balancing bias and variance:

1. Calculates temporal difference (TD) errors: 
   ```python
   delta = rewards[:, t] + self.gamma * last_value - values[:, t]
   ```
   
2. Recursively computes advantages:
   ```python
   last_advantage = delta + self.gamma * self.lambda_ * last_advantage
   ```

GAE with λ=1 is equivalent to Monte Carlo returns, while λ=0 is equivalent to TD(0) returns.

Sources: [labml_nn/rl/ppo/gae.py](), [docs/rl/ppo/gae.html]()

### PPO Experiment

The experiment implementation demonstrates training a PPO agent on Atari Breakout:

1. Creates multiple worker processes for parallel environment sampling
2. Samples trajectories using the current policy
3. Calculates advantages using GAE
4. Updates the policy using mini-batch gradient descent
5. Tracks metrics during training

The neural network model consists of a convolutional backbone that processes game frames followed by separate heads for the policy (action probabilities) and value function.

Sources: [labml_nn/rl/ppo/experiment.py]()

## Deep Q Networks (DQN)

DQN is a value-based reinforcement learning algorithm that uses a neural network to approximate Q-values.

### DQN Key Components

```mermaid
flowchart TB
    subgraph "DQN Implementation"
        QFuncLoss["QFuncLoss: TD Error"]
        ReplayBuffer["ReplayBuffer: Prioritized Experience Replay"]
        DuelingNetwork["Model: Dueling Network Architecture"]
        Trainer["Trainer: Training & Experience Collection"]
        TargetNetwork["Target Network: Stable Learning"]
    end

    subgraph "Training Flow"
        Collect["Collect experiences with ε-greedy"]
        Store["Store in prioritized replay buffer"]
        Sample["Sample batch with priorities"]
        ComputeLoss["Compute TD errors and loss"]
        UpdateNet["Update Q-network"]
        UpdateTarget["Periodically update target network"]
    end

    Collect --> Store
    Store --> Sample
    Sample --> ComputeLoss
    ComputeLoss --> UpdateNet
    UpdateNet --> UpdateTarget
    UpdateTarget --> Collect

    QFuncLoss --> ComputeLoss
    ReplayBuffer --> Store
    ReplayBuffer --> Sample
    DuelingNetwork --> Collect
    DuelingNetwork --> ComputeLoss
    TargetNetwork --> ComputeLoss
```

Sources: [labml_nn/rl/dqn/__init__.py](), [labml_nn/rl/dqn/model.py](), [labml_nn/rl/dqn/replay_buffer.py](), [labml_nn/rl/dqn/experiment.py]()

### Q-Function Loss

DQN aims to minimize the temporal difference (TD) error between the current Q-value estimate and the target:

```python
# Current Q-value for the taken action
q_sampled_action = q.gather(-1, action.to(torch.long).unsqueeze(-1)).squeeze(-1)

# Target Q-value (with Double Q-learning)
best_next_action = torch.argmax(double_q, -1)  # Action selection from online network
best_next_q_value = target_q.gather(-1, best_next_action.unsqueeze(-1)).squeeze(-1)  # Value from target network

# TD target
q_update = reward + self.gamma * best_next_q_value * (1 - done)

# TD error used for prioritized replay
td_error = q_sampled_action - q_update
```

DQN uses a separate target network (updated less frequently) to stabilize learning.

Sources: [labml_nn/rl/dqn/__init__.py:34-165]()

### Dueling Network Architecture

The implementation uses a dueling network architecture that separates the state value and action advantage functions:

```mermaid
flowchart TB
    Input["Input: 4x84x84 Game Frames"] --> ConvLayers["Convolutional Layers"]
    ConvLayers --> Flatten["Flatten: 7x7x64 → 3136"]
    Flatten --> SharedLayer["Shared Layer: 512 units"]
    
    SharedLayer --> ValueStream["Value Stream:
    256 units → 1 unit (V)"]
    
    SharedLayer --> AdvantageStream["Advantage Stream:
    256 units → Action values (A)"]
    
    ValueStream --> Combine["Q(s,a) = V(s) + (A(s,a) - mean(A(s,·)))"]
    AdvantageStream --> Combine
    
    Combine --> Output["Output: Q-values for each action"]
```

This architecture allows the network to learn which states are valuable without having to learn the effect of each action for each state.

Sources: [labml_nn/rl/dqn/model.py]()

### Prioritized Experience Replay

The implementation uses prioritized experience replay to sample important transitions more frequently:

1. Transitions are stored with priorities based on their TD error: `p_i = |δ_i| + ε`
2. Sampling probability is proportional to priority raised to power α: `P(i) ∝ p_i^α`
3. Importance sampling weights correct for the bias in the update: `w_i = (1/N * 1/P(i))^β`
4. Binary segment trees enable efficient implementation of sum and minimum operations

The buffer implementation uses efficient binary segment trees for operations like finding the sum of priorities and sampling based on priorities.

Sources: [labml_nn/rl/dqn/replay_buffer.py]()

### DQN Experiment

The experiment demonstrates training a DQN agent on Atari Breakout:

1. Creates worker processes for environment interaction
2. Collects experiences using ε-greedy exploration
3. Stores transitions in the prioritized replay buffer
4. Samples batches and updates the network
5. Periodically updates the target network
6. Schedules exploration and prioritized replay parameters

Sources: [labml_nn/rl/dqn/experiment.py]()

## Training Infrastructure

Both PPO and DQN implementations share common training infrastructure patterns:

```mermaid
flowchart LR
    subgraph "Common Training Infrastructure"
        direction TB
        Worker["Worker Processes"]
        Tracking["Tracking & Logging"]
        Hyperparams["Dynamic Hyperparameters"]
        Experience["Experience Collection"]
    end
    
    subgraph "Algorithm-Specific Components"
        direction TB
        PPO["PPO Components"]
        DQN["DQN Components"]
    end
    
    Worker --> Experience
    Experience --> |"PPO"|PPO
    Experience --> |"DQN"|DQN
    PPO --> Tracking
    DQN --> Tracking
    Hyperparams --> PPO
    Hyperparams --> DQN
```

Key shared patterns include:
- Worker processes for parallel sampling
- Common observation preprocessing
- Metrics tracking and logging
- Dynamic hyperparameters (learning rate, exploration rate, etc.)
- Structured training loops

Sources: [labml_nn/rl/ppo/experiment.py](), [labml_nn/rl/dqn/experiment.py](), [labml_nn/rl/game.py]()

## Summary

The reinforcement learning implementations in this repository provide clear, modular, and well-documented implementations of PPO and DQN algorithms. They include key enhancements like:

1. Generalized Advantage Estimation for PPO
2. Dueling Network Architecture for DQN
3. Prioritized Experience Replay for DQN
4. Double Q-learning for stability in DQN
5. Efficient parallel environment sampling

These implementations serve as educational references for understanding reinforcement learning algorithms and building blocks for further research and applications.

Sources: [labml_nn/rl/__init__.py]()

---

