<!-- source: DeepWiki mcp.deepwiki.com · repo Paulescu/hands-on-rl · page 5 Lunar Lander Environment (Policy Gradients) · fetched 2026-12-07 -->

# Lunar Lander Environment (Policy Gradients)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [04_lunar_lander/README.md](04_lunar_lander/README.md)
- [04_lunar_lander/notebooks/01_random_agent_baseline.ipynb](04_lunar_lander/notebooks/01_random_agent_baseline.ipynb)
- [04_lunar_lander/notebooks/02_vanilla_policy_gradient_with_rewards_as_weights.ipynb](04_lunar_lander/notebooks/02_vanilla_policy_gradient_with_rewards_as_weights.ipynb)
- [04_lunar_lander/requirements.txt](04_lunar_lander/requirements.txt)
- [04_lunar_lander/saved_agents/readme.md](04_lunar_lander/saved_agents/readme.md)
- [04_lunar_lander/tensorboard_logs/readme.md](04_lunar_lander/tensorboard_logs/readme.md)

</details>



This document provides a comprehensive overview of the Lunar Lander environment implementation in the hands-on-rl repository, focusing on the policy gradient methods used to solve this challenging control problem. This module represents the most advanced reinforcement learning technique covered in the course, building upon the knowledge from earlier environments such as Cart Pole (see [Cart Pole Environment (Q-Learning)](#4)).

## Overview of Lunar Lander

The Lunar Lander environment tasks an agent with safely landing a spacecraft on the lunar surface. This environment requires more sophisticated control strategies than previous environments, making it an ideal candidate for demonstrating policy gradient methods.

```mermaid
graph TD
    subgraph "Lunar Lander Environment"
        LL["LunarLander-v2"] --> |"8D state"| Agent
        Agent --> |"4 discrete actions"| LL
        LL --> |"reward"| Agent
    end
    
    subgraph "Agent Components"
        Agent --> Policy["Policy Network"]
        Policy --> |"stochastic policy"| Actions["Action Distribution"]
        Actions --> |"sample"| FinalAction["Selected Action"]
    end
    
    subgraph "Learning Process"
        Trajectory["Trajectory Collection"] --> |"states, actions, rewards"| GradientCalc["Policy Gradient Calculation"]
        GradientCalc --> |"update"| Policy
    end
```

Sources: [04_lunar_lander/notebooks/01_random_agent_baseline.ipynb:59-66](), [04_lunar_lander/notebooks/02_vanilla_policy_gradient_with_rewards_as_weights.ipynb:56-57]()

## Environment Specifications

The Lunar Lander environment (`LunarLander-v2`) from OpenAI Gym presents a challenging control task with the following characteristics:

| Component | Description |
|-----------|-------------|
| **State Space** | 8-dimensional vector including position, velocity, angle, and leg contact information |
| **Action Space** | 4 discrete actions: do nothing, fire left engine, fire main engine, fire right engine |
| **Reward System** | +100 for landing, -100 for crashing, fuel usage penalties, and shaping rewards for approaching the landing pad |
| **Episode Termination** | Landing safely, crashing, or flying out of bounds |
| **Success Criteria** | Landing safely with a total reward of 200+ points |

The environment is considered solved when the agent achieves an average reward of 200+ over 100 consecutive episodes.

Sources: [04_lunar_lander/notebooks/01_random_agent_baseline.ipynb:65-66]()

## Random Agent Baseline

Before implementing sophisticated algorithms, a random agent provides performance baseline. The random agent simply selects actions uniformly at random without considering the state of the environment.

```mermaid
classDiagram
    class RandomAgent {
        +env
        +act(state) : int
    }
    
    note for RandomAgent "Returns random action from env.action_space"
```

The random agent performs poorly, achieving:
- Average reward: approximately -200
- Success rate: 0%

This baseline establishes the difficulty of the task and provides a lower bound for evaluating more sophisticated approaches.

Sources: [04_lunar_lander/notebooks/01_random_agent_baseline.ipynb:84-97](), [04_lunar_lander/notebooks/01_random_agent_baseline.ipynb:125-168]()

## Policy Gradient Approach

The repository implements the Vanilla Policy Gradient (VPG) approach with two variations for computing gradient weights:

1. **Rewards as weights**: Uses the raw episode rewards to weight policy gradients
2. **Rewards-to-go as weights**: Uses future rewards from each timestep to weight policy gradients, which often provides better learning signals

```mermaid
graph LR
    subgraph "VPGAgent Implementation"
        PolicyNet["PolicyNetwork"] --> |"forward"| ActionProbs["Action Probabilities"]
        ActionProbs --> |"sample"| Actions["Selected Actions"]
        
        Trajectory["Trajectories (s,a,r)"] --> |"compute"| GradientWeights["Gradient Weights"]
        
        GradientWeights --> |"options"| RawRewards["Rewards as Weights"]
        GradientWeights --> |"options"| RTG["Rewards-to-Go as Weights"]
        
        RawRewards --> PolicyGradient["Policy Gradient"]
        RTG --> PolicyGradient
        
        PolicyGradient --> |"update"| PolicyNet
    end
```

Sources: [04_lunar_lander/notebooks/02_vanilla_policy_gradient_with_rewards_as_weights.ipynb:89-96]()

## Policy Network Architecture

The policy network is a neural network that maps states to action probabilities. The implementation uses a simple feed-forward architecture:

```mermaid
graph LR
    Input["Input Layer (8)"] --> |"Linear + ReLU"| H1["Hidden Layer (16)"]
    H1 --> |"Linear + ReLU"| H2["Hidden Layer (16)"]
    H2 --> |"Linear"| Output["Output Layer (4)"]
    Output --> |"Softmax"| ActionProbs["Action Probabilities"]
```

The network architecture consists of:
- Input layer: 8 neurons (matching the state dimension)
- Two hidden layers: 16 neurons each with ReLU activation
- Output layer: 4 neurons (matching the action space)
- Softmax activation on outputs to produce action probabilities

Network parameters total 484, as shown in the notebook output.

Sources: [04_lunar_lander/notebooks/02_vanilla_policy_gradient_with_rewards_as_weights.ipynb:77-96]()

## Training Process

The training process for policy gradients involves:

1. Collecting trajectories (state, action, reward sequences) by executing the current policy
2. Computing returns (total rewards or rewards-to-go) for each timestep
3. Computing policy gradients using these returns as weights
4. Updating the policy network via gradient ascent
5. Evaluating the updated policy periodically

```mermaid
sequenceDiagram
    participant A as VPGAgent
    participant P as PolicyNetwork
    participant E as Environment
    participant L as TensorBoard Logger
    
    A->>P: Initialize network parameters
    loop Each epoch
        A->>E: Collect trajectory using current policy
        E->>A: Return states, actions, rewards
        A->>A: Compute gradient weights (rewards or rewards-to-go)
        A->>P: Compute policy gradient and update network
        A->>E: Evaluate updated policy
        E->>A: Return evaluation metrics
        A->>L: Log metrics (reward, loss)
    end
    A->>A: Save best policy
```

Key hyperparameters include:
- Learning rate: 3e-3
- Hidden layer sizes: [16, 16]
- Gradient weights: 'rewards' or 'rewards-to-go'

Sources: [04_lunar_lander/notebooks/02_vanilla_policy_gradient_with_rewards_as_weights.ipynb:142-860]()

## Evaluation and Logging

The training process includes robust logging and evaluation mechanisms:

1. **Regular Evaluation**: Every 10 epochs, the agent is evaluated over 100 episodes to compute average reward and success rate.
2. **TensorBoard Integration**: Training metrics are logged to TensorBoard, allowing real-time visualization of learning progress.
3. **Model Saving**: The best performing model (based on average reward) is saved for later use.

```mermaid
graph TD
    Training["Training Loop"] --> |"metrics"| Logger["TensorBoard Logger"]
    Training --> |"best model"| ModelSaver["Model Saver"]
    Training --> |"every 10 epochs"| Evaluation["Evaluation Loop"]
    Evaluation --> |"success rate, avg reward"| Logger
    
    Logger --> |"writes to"| LogDir["tensorboard_logs/"]
    ModelSaver --> |"saves to"| ModelDir["saved_agents/"]
```

The model is evaluated on:
- Average reward over 100 episodes
- Success rate (percentage of successful landings)

Sources: [04_lunar_lander/notebooks/02_vanilla_policy_gradient_with_rewards_as_weights.ipynb:126-132](), [04_lunar_lander/tensorboard_logs/readme.md:1-2](), [04_lunar_lander/saved_agents/readme.md:1]()

## Performance and Results

With vanilla policy gradient using rewards as weights, the agent shows steady improvement but struggles to achieve consistent successful landings. Training for 300+ epochs produces:

- Starting performance: Average reward around -200, 0% success rate
- After training: Average reward improves to around -150, with occasional but inconsistent successful landings

Using rewards-to-go as weights typically provides better and more stable learning compared to raw rewards, though both approaches require significant training time to master the lunar landing task.

Sources: [04_lunar_lander/notebooks/02_vanilla_policy_gradient_with_rewards_as_weights.ipynb:152-860]()

## System Integration

The Lunar Lander implementation integrates with other repository components through:

1. **Environment Interface**: Standard OpenAI Gym interface for environment interactions
2. **Logging Infrastructure**: TensorBoard integration for visualizing training progress
3. **Model Saving**: Consistent API for saving and loading trained agents
4. **Utility Functions**: Shared utilities for training, evaluation, and visualization

```mermaid
graph TD
    subgraph "Lunar Lander Module"
        VPG["VPGAgent"] --> Gym["OpenAI Gym Interface"]
        VPG --> PolicyNet["Policy Network"]
        VPG --> Logger["TensorBoard Logger"]
        VPG --> ModelIO["Model Saving/Loading"]
    end
    
    subgraph "Common Components"
        Utils["Utility Functions"] --> Train["Training Loops"]
        Utils --> Eval["Evaluation Functions"]
        Utils --> Log["Logging Utilities"]
    end
    
    VPG --> Utils
```

Sources: [04_lunar_lander/README.md:1-87](), [04_lunar_lander/notebooks/02_vanilla_policy_gradient_with_rewards_as_weights.ipynb:89-132]()

## Conclusion

The Lunar Lander environment with Policy Gradients represents the most advanced reinforcement learning implementation in the repository. This approach demonstrates:

1. The transition from value-based methods (previous modules) to policy-based methods
2. Direct optimization of the policy function via gradient ascent
3. The importance of proper credit assignment in reinforcement learning (rewards vs. rewards-to-go)
4. Neural network architecture for policy representation in complex control tasks

For more detailed implementations of specific components, see the subsequent pages on [Policy Network Architecture](#5.1) and [Vanilla Policy Gradient Implementation](#5.2).

---

