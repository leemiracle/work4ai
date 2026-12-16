<!-- source: DeepWiki mcp.deepwiki.com · repo simoninithomas/Deep_reinforcement_learning_Course · extra page Advantage Actor-Critic (A2C) · fetched 2026-12-07 -->

# Advantage Actor-Critic (A2C)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb](A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb)
- [A2C with Sonic the Hedgehog/agent.py](A2C with Sonic the Hedgehog/agent.py)
- [A2C with Sonic the Hedgehog/architecture.py](A2C with Sonic the Hedgehog/architecture.py)
- [A2C with Sonic the Hedgehog/models/260/model.ckpt.data-00000-of-00001](A2C with Sonic the Hedgehog/models/260/model.ckpt.data-00000-of-00001)
- [A2C with Sonic the Hedgehog/models/260/model.ckpt.index](A2C with Sonic the Hedgehog/models/260/model.ckpt.index)
- [A2C with Sonic the Hedgehog/models/260/model.ckpt.meta](A2C with Sonic the Hedgehog/models/260/model.ckpt.meta)
- [A2C with Sonic the Hedgehog/play.py](A2C with Sonic the Hedgehog/play.py)

</details>



This document explains the Advantage Actor-Critic (A2C) implementation for playing Sonic the Hedgehog in the Deep Reinforcement Learning Course repository. For information about other policy gradient methods like REINFORCE, see [REINFORCE Monte Carlo Policy Gradients](#2.1), and for advanced implementations like PPO, see [Proximal Policy Optimization](#2.3).

## 1. Algorithm Overview

Advantage Actor-Critic combines two key components: an actor (policy network) that determines which actions to take, and a critic (value network) that evaluates states to guide the actor's decisions. Unlike vanilla policy gradients, A2C uses the advantage function to reduce variance in training, enabling more stable learning.

The advantage function measures how much better an action is compared to the average action in a given state:

```
A(s,a) = Q(s,a) - V(s)
```

Where Q(s,a) is the expected return of taking action a in state s, and V(s) is the expected return from state s.

### A2C Architecture Diagram

```mermaid
flowchart TD
    subgraph "A2C Components"
        Actor["Actor (Policy Network)"] --> ActionProb["Action Probabilities"]
        Critic["Critic (Value Network)"] --> StateValue["State Value V(s)"]
        Env["Environment: Sonic"] --> State["State (Game Frames)"]
        State --> Actor
        State --> Critic
        ActionProb --> Action["Action Selection"]
        Action --> Env
        Env --> Reward["Reward"]
        Reward --> Advantage["Advantage Calculation"]
        StateValue --> Advantage
        Advantage --> Update["Network Update"]
        Update --> Actor
        Update --> Critic
    end
```

Sources: [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb:145-239]()

## 2. Neural Network Architecture

The A2C implementation uses a neural network with shared layers for feature extraction and separate heads for policy and value outputs. This approach allows the network to learn common representations while specializing in both actor and critic functions.

### Network Architecture Diagram

```mermaid
flowchart TD
    Input["Input (Game Frames)"] --> Normalize["Normalize Frames"]
    Normalize --> Conv1["Conv2D: 32 filters, 8x8 kernel, stride 4"]
    Conv1 --> Conv2["Conv2D: 64 filters, 4x4 kernel, stride 2"]
    Conv2 --> Conv3["Conv2D: 64 filters, 3x3 kernel, stride 1"]
    Conv3 --> Flatten["Flatten"]
    Flatten --> FC["Fully Connected: 512 units"]
    FC --> PolicyHead["Policy Head\nFC layer"]
    FC --> ValueHead["Value Head\nFC layer"]
    PolicyHead --> ActionProbs["Action Probabilities"]
    ValueHead --> Value["State Value V(s)"]
```

Sources: [A2C with Sonic the Hedgehog/architecture.py:28-69]()

The network architecture is defined in the `A2CPolicy` class with the following components:

- **Input Processing**: Game frames are normalized by dividing by 255
- **Convolutional Layers**: Three convolutional layers extract spatial features
- **Shared FC Layer**: A fully connected layer with 512 units
- **Policy Head**: Outputs action probabilities
- **Value Head**: Outputs the estimated state value

Sources: [A2C with Sonic the Hedgehog/architecture.py:56-68]()

## 3. Environment Preprocessing

Before feeding game frames to the neural network, the environment applies several preprocessing steps:

1. Converting frames to grayscale
2. Resizing frames to 96x96
3. Stacking 4 frames together to capture temporal information
4. Discretizing the action space to limit possible actions
5. Scaling rewards for better training stability

```mermaid
flowchart LR
    GameFrame["Raw Game Frame"] --> Gray["Convert to Grayscale"]
    Gray --> Resize["Resize to 96x96"]
    Resize --> Stack["Stack 4 Frames"]
    Stack --> Network["Neural Network"]
    
    subgraph "Action Processing"
        Actions["Possible Actions"] --> Discretize["Discretize Actions"]
        Discretize --> ActionSpace["Limited Action Space"]
    end
    
    subgraph "Reward Processing"
        RawReward["Raw Reward"] --> Scale["Scale Reward"]
        Scale --> ProcessedReward["Processed Reward"]
    end
```

Sources: [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb:114-139]()

## 4. Training Process

The A2C training process alternates between collecting experiences and updating the network using calculated advantages.

### Advantage Calculation

The implementation uses Generalized Advantage Estimation (GAE) to calculate advantages, which provides a good balance between bias and variance:

```
Advantage = δₜ + γλδₜ₊₁ + γ²λ²δₜ₊₂ + ...
```

Where:
- δₜ = rₜ + γV(sₜ₊₁) - V(sₜ) (the TD error)
- γ is the discount factor (0.99)
- λ is the GAE parameter (0.95)

### Training Loop

```mermaid
sequenceDiagram
    participant Runner
    participant Environment
    participant StepModel
    participant TrainModel
    
    Runner->>Environment: Reset environments
    Environment->>Runner: Initial observations
    loop For each update
        loop Collect experiences (2048 steps)
            Runner->>StepModel: Forward pass (observations)
            StepModel->>Runner: Actions, values
            Runner->>Environment: Take actions
            Environment->>Runner: Next observations, rewards, dones
            Runner->>Runner: Store experiences
        end
        Runner->>Runner: Calculate advantages using GAE
        Runner->>TrainModel: Update policy and value networks
    end
```

Sources: [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb:213-239](), [A2C with Sonic the Hedgehog/agent.py:25-36]()

## 5. Implementation Details

### Model Components

The codebase separates the A2C implementation into several key components:

1. **Policy Architecture** (`A2CPolicy` class): Defines the neural network structure
2. **Model**: Creates the training and step models, handles saving/loading weights
3. **Runner**: Collects experiences by running the agent in the environment
4. **Training Function**: Coordinates the training loop and updates

### Key Hyperparameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| nsteps | 2048 | Steps per environment before update |
| total_timesteps | 10000000 | Total training steps |
| gamma | 0.99 | Discount factor |
| lam | 0.95 | GAE parameter |
| vf_coef | 0.5 | Value function loss coefficient |
| ent_coef | 0.01 | Entropy regularization coefficient |
| lr | 2e-4 | Learning rate |
| max_grad_norm | 0.5 | Gradient clipping threshold |

Sources: [A2C with Sonic the Hedgehog/agent.py:26-35]()

## 6. Running the Agent

### Training

To train the A2C agent on Sonic the Hedgehog environments:

1. Ensure you have the game legally acquired (through Steam)
2. Follow the environment setup instructions
3. Run `python agent.py` to start training

The training process uses 13 different Sonic environments simultaneously to improve generalization.

Sources: [A2C with Sonic the Hedgehog/agent.py:15-39](), [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb:73-83]()

### Playing with a Trained Agent

To watch a trained agent play:

1. Modify the environment in `play.py` if desired
2. Run `python play.py` to see the agent in action

The script will load the saved model weights and visualize the agent playing.

Sources: [A2C with Sonic the Hedgehog/play.py:15-31](), [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb:73-83]()

## 7. Monitoring and Evaluation

During training, the implementation tracks the explained variance, which measures how well the value function predicts returns:

```
ev = 1 - Variance[y - ypredicted] / Variance[y]
```

This metric helps in diagnosing training issues:
- ev = 0: The value function is no better than predicting zero
- ev < 0: The value function is worse than predicting zero (overfitting)
- ev = 1: Perfect prediction

The goal is for this value to approach 1 during training.

Sources: [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb:220-239]()

## 8. Relation to Other Algorithms

A2C serves as a foundation for more advanced policy gradient methods like PPO (Proximal Policy Optimization). The key differences are:

| Algorithm | Key Features | Advantages |
|-----------|--------------|------------|
| REINFORCE | Uses full episode returns | Simple implementation |
| A2C | Uses advantage function and critic | Reduced variance, better sample efficiency |
| PPO | Uses clipped objective function | More stable updates, better performance |

Sources: [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb:7-16]()

A2C addresses the high variance issue in vanilla policy gradients by using a critic network to estimate state values, resulting in more stable training and better sample efficiency.

---

