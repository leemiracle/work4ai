<!-- source: DeepWiki mcp.deepwiki.com · repo simoninithomas/Deep_reinforcement_learning_Course · extra page Doom · fetched 2026-12-07 -->

# Doom

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dueling Double DQN with PER and fixed-q targets/assets/stack.png](Dueling Double DQN with PER and fixed-q targets/assets/stack.png)
- [Dueling Double DQN with PER and fixed-q targets/deadly_corridor.cfg](Dueling Double DQN with PER and fixed-q targets/deadly_corridor.cfg)
- [Dueling Double DQN with PER and fixed-q targets/deadly_corridor.wad](Dueling Double DQN with PER and fixed-q targets/deadly_corridor.wad)
- [Dueling Double DQN with PER and fixed-q targets/deadly_corridor_testing.cfg](Dueling Double DQN with PER and fixed-q targets/deadly_corridor_testing.cfg)
- [Dueling Double DQN with PER and fixed-q targets/models/models link.txt](Dueling Double DQN with PER and fixed-q targets/models/models link.txt)
- [Policy Gradients/Doom Deathmatch/assets/Preview.png](Policy Gradients/Doom Deathmatch/assets/Preview.png)
- [Policy Gradients/Doom Deathmatch/assets/doom.gif](Policy Gradients/Doom Deathmatch/assets/doom.gif)
- [Policy Gradients/Doom Deathmatch/assets/doomPG1.png](Policy Gradients/Doom Deathmatch/assets/doomPG1.png)
- [Policy Gradients/Doom Deathmatch/assets/stack.png](Policy Gradients/Doom Deathmatch/assets/stack.png)
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb](Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb)
- [Policy Gradients/Doom/_vizdoom.ini](Policy Gradients/Doom/_vizdoom.ini)
- [Policy Gradients/Doom/assets/Preview.png](Policy Gradients/Doom/assets/Preview.png)
- [Policy Gradients/Doom/assets/stack.png](Policy Gradients/Doom/assets/stack.png)
- [Policy Gradients/Doom/health_gathering.cfg](Policy Gradients/Doom/health_gathering.cfg)
- [Policy Gradients/Doom/health_gathering.wad](Policy Gradients/Doom/health_gathering.wad)
- [Policy Gradients/Doom/models/checkpoint](Policy Gradients/Doom/models/checkpoint)

</details>



## Overview

This page documents the Doom environment implementations used in the repository, focusing on how the Doom-based scenarios are integrated with reinforcement learning algorithms. The Doom environments provide a first-person perspective challenge that requires agents to learn navigation, target acquisition, and resource management in 3D spaces. This document covers both the Health Gathering scenario using REINFORCE algorithm and configuration details for using Doom with various reinforcement learning approaches.

For information about REINFORCE algorithm implementation details, see [REINFORCE Monte Carlo Policy Gradients](#2.1).

Sources: [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:1-95]()

## Doom Environment Overview

### VizDoom Integration

The repository uses VizDoom, a Doom-based AI research platform that allows reinforcement learning agents to interact with Doom scenarios. VizDoom provides a customizable environment with configurable game mechanics, observations, and reward structures.

```mermaid
flowchart TD
    subgraph "Doom Environment Architecture"
        VZ["VizDoom"] --> |"Provides"| GE["Game Engine"]
        GE --> |"Renders"| SR["State Representation"]
        GE --> |"Executes"| A["Actions"]
        GE --> |"Calculates"| R["Rewards"]
        
        subgraph "Agent Interaction"
            SR --> |"Observation"| PP["Preprocessing"]
            PP --> |"Input"| NN["Neural Network"]
            NN --> |"Decides"| A
            A --> |"Affects"| GE
            GE --> |"Returns"| R
            R --> |"Reinforces"| NN
        end
    end
```

Sources: 
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:120-131]()
- [Policy Gradients/Doom/health_gathering.cfg:1-37]()

### Scenarios

The repository implements two main Doom scenarios:

1. **Health Gathering**: The agent learns to survive in an environment with a toxic floor by collecting health kits. The agent must navigate and collect medkits that periodically drop from the ceiling.

2. **Deadly Corridor**: Used in the Dueling Double DQN implementation, this scenario requires the agent to navigate through a corridor filled with enemies and reach the exit.

```mermaid
flowchart LR
    subgraph "Doom Scenarios"
        HG["Health Gathering"] -->|"Features"| HGF["- Toxic floor
- Medkits collection
- Health management
- Survival objective"]
        
        DC["Deadly Corridor"] -->|"Features"| DCF["- Enemy combat
- Corridor navigation
- Ammunition management
- Reaching exit objective"]
    end
```

Sources:
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:135-158]()
- [Policy Gradients/Doom/health_gathering.cfg:1-37]()
- [Dueling Double DQN with PER and fixed-q targets/deadly_corridor.cfg:1-44]()

## Health Gathering Scenario Details

The Health Gathering scenario places the agent in an environment where:

- The floor is acidic and periodically damages the player
- Medkits are spread throughout the area and new ones fall periodically
- The episode ends when the player dies (health reaches zero) or on timeout
- The objective is to survive as long as possible by collecting medkits

```
Environment Configuration Highlights:
- living_reward = 1 (reward for each frame survived)
- death_penalty = 100
- Available actions: turn left, turn right, move forward
- Available game variables: HEALTH
```

Sources:
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:142-158]()
- [Policy Gradients/Doom/health_gathering.cfg:5-37]()

## Environment Setup and Configuration

### Creating the Environment

The environment is created through the VizDoom API, which loads configuration files that define the scenario parameters, available actions, and rendering options.

```python
def create_environment():
    game = DoomGame()
    
    # Load the correct configuration
    game.load_config("health_gathering.cfg")
    
    # Load the correct scenario
    game.set_doom_scenario_path("health_gathering.wad")
    
    game.init()
    
    # Here our possible actions
    # [[1,0,0],[0,1,0],[0,0,1]]
    possible_actions = np.identity(3,dtype=int).tolist()
    
    return game, possible_actions
```

Sources:
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:159-187]()

### Action Space

In the Health Gathering scenario, the agent has three possible actions:
1. Turn left 
2. Turn right
3. Move forward

These actions are encoded as one-hot vectors: `[[1,0,0], [0,1,0], [0,0,1]]`

Sources:
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:170-185]()
- [Policy Gradients/Doom/health_gathering.cfg:27-36]()

## State Preprocessing Pipeline

Before feeding the environment's raw visual input to the neural network, several preprocessing steps are applied to simplify the state representation and improve learning efficiency.

```mermaid
flowchart LR
    subgraph "Frame Preprocessing Pipeline"
        RAW["Raw Frame"] --> CROP["Crop Frame"]
        CROP --> NORM["Normalize Pixel Values"]
        NORM --> RESIZE["Resize to 84x84"]
        RESIZE --> STACK["Stack 4 Frames"]
        STACK --> STATE["Final State Input"]
    end
```

### Frame Preprocessing Steps

1. **Cropping**: Remove the roof from the frame as it contains no useful information
   ```python
   cropped_frame = frame[80:,:]
   ```

2. **Normalization**: Scale pixel values to the range [0, 1]
   ```python
   normalized_frame = cropped_frame/255.0
   ```

3. **Resizing**: Resize the frame to 84x84 pixels
   ```python
   preprocessed_frame = transform.resize(normalized_frame, [84,84])
   ```

4. **Frame Stacking**: Stack 4 consecutive frames to provide temporal information about motion

Sources:
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:201-255]()
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:286-315]()

### Frame Stacking

Frame stacking is particularly important as it helps the agent perceive motion and temporal changes. The implementation uses a deque data structure to maintain a history of 4 frames.

```mermaid
flowchart TD
    subgraph "Frame Stacking Process"
        F1["Frame 1"] --> DEQUE["Deque (Max Length 4)"]
        F2["Frame 2"] --> DEQUE
        F3["Frame 3"] --> DEQUE
        F4["Frame 4"] --> DEQUE
        DEQUE --> |"Stack along depth dimension"| S["Stacked State (84x84x4)"]
    end
```

This provides the agent with a sense of motion, as a single frame would not contain information about the direction and speed of moving objects.

Sources:
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:261-315]()
- [Policy Gradients/Doom/assets/stack.png:1-5]()

## Policy Gradient Network Architecture

The REINFORCE implementation for Doom uses a convolutional neural network to process the visual input and output action probabilities. The network consists of several convolutional layers followed by fully connected layers.

```mermaid
flowchart TD
    subgraph "Policy Gradient Network Architecture"
        Input["Inputs (84x84x4)"] --> CONV1["Conv2D (32 filters, 8x8, stride 4)"]
        CONV1 --> BN1["Batch Normalization"]
        BN1 --> ACT1["ELU Activation"]
        ACT1 --> CONV2["Conv2D (64 filters, 4x4, stride 2)"]
        CONV2 --> BN2["Batch Normalization"]
        BN2 --> ACT2["ELU Activation"]
        ACT2 --> CONV3["Conv2D (128 filters, 4x4, stride 2)"]
        CONV3 --> BN3["Batch Normalization"]
        BN3 --> ACT3["ELU Activation"]
        ACT3 --> FLAT["Flatten"]
        FLAT --> FC["Fully Connected (512 units)"]
        FC --> LOGITS["Logits (3 units)"]
        LOGITS --> SOFTMAX["Softmax Action Distribution"]
    end
```

The network produces a probability distribution over the three possible actions, and the agent samples from this distribution to determine its next action.

Sources:
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:394-527]()
- [Policy Gradients/Doom/assets/doomPG.png:1-4]()

## Training Process

### REINFORCE Algorithm Implementation

The REINFORCE algorithm is a Monte Carlo policy gradient method that:
1. Collects complete episodes
2. Calculates returns (discounted sum of rewards) for each timestep
3. Updates the policy to increase the probability of actions that led to higher returns

```mermaid
flowchart TD
    subgraph "REINFORCE Training Flow"
        START["Start Training Loop"] --> INIT["Initialize Batch"]
        INIT --> COLLECT["Collect Episodes"]
        COLLECT --> |"For each step"| ACT["Sample Action from Policy"]
        ACT --> EXEC["Execute Action"]
        EXEC --> STORE["Store State, Action, Reward"]
        STORE --> EPEND{"Episode\nEnd?"}
        EPEND -->|"No"| ACT
        EPEND -->|"Yes"| DISC["Calculate Discounted Rewards"]
        DISC --> BATCHEND{"Batch\nComplete?"}
        BATCHEND -->|"No"| COLLECT
        BATCHEND -->|"Yes"| UPDATE["Update Policy Parameters"]
        UPDATE --> NEXT["Next Batch"]
    end
```

### Reward Discounting

A key aspect of the REINFORCE algorithm is the calculation of discounted rewards:

```python
def discount_and_normalize_rewards(episode_rewards):
    discounted_episode_rewards = np.zeros_like(episode_rewards)
    cumulative = 0.0
    for i in reversed(range(len(episode_rewards))):
        cumulative = cumulative * gamma + episode_rewards[i]
        discounted_episode_rewards[i] = cumulative
    
    mean = np.mean(discounted_episode_rewards)
    std = np.std(discounted_episode_rewards)
    discounted_episode_rewards = (discounted_episode_rewards - mean) / (std)

    return discounted_episode_rewards
```

This function:
1. Calculates the cumulative discounted sum of rewards for each timestep
2. Normalizes the rewards (mean 0, std 1) to reduce variance in gradient estimates

Sources:
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:321-345]()
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:597-683]()

### Hyperparameters

The training process is controlled by several hyperparameters:

| Hyperparameter | Value | Description |
|----------------|-------|-------------|
| Learning Rate | 0.002 | Step size for gradient descent optimizer |
| Number of Epochs | 500 | Total training epochs |
| Batch Size | 1000 | Number of timesteps per batch (not episodes) |
| Gamma | 0.95 | Discount factor for future rewards |
| State Size | [84, 84, 4] | Dimensions of input state |
| Action Size | 3 | Number of possible actions |
| Stack Size | 4 | Number of frames stacked together |

Sources:
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:346-378]()

### Batch Collection and Training

The training loop collects complete episodes until it has at least `batch_size` timesteps, then updates the policy network:

```python
# Make a batch of experiences
states_mb, actions_mb, rewards_of_batch, discounted_rewards_mb, nb_episodes_mb = make_batch(batch_size, stacked_frames)

# Update the policy network
loss_, _ = sess.run(
    [PGNetwork.loss, PGNetwork.train_opt], 
    feed_dict={
        PGNetwork.inputs_: states_mb.reshape((len(states_mb), 84, 84, 4)),
        PGNetwork.actions: actions_mb,
        PGNetwork.discounted_episode_rewards_: discounted_rewards_mb
    }
)
```

This approach ensures that the policy is updated using complete episodes, as required by the REINFORCE algorithm.

Sources:
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:763-824]()

## Model Performance and Visualization

The training progress is tracked using TensorBoard, which logs:
- Loss values
- Mean reward per batch 
- Total rewards

The model is saved every 10 epochs to allow for later evaluation or resuming training.

```python
# Save Model
if epoch % 10 == 0:
    saver.save(sess, "./models/model.ckpt")
    print("Model saved")
```

Sources:
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:552-572]()
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:818-833]()
- [Policy Gradients/Doom/assets/doom.gif:1-4]()

## Alternative Doom Implementation: Deadly Corridor with Dueling Double DQN

While the main focus of this document is on the Health Gathering scenario with REINFORCE, the repository also contains an implementation of the Deadly Corridor scenario using Dueling Double DQN with Prioritized Experience Replay (PER).

### Scenario Differences

The Deadly Corridor scenario requires the agent to:
- Navigate through a narrow corridor
- Deal with enemies and obstacles
- Reach the exit at the end of the corridor

The configuration provides more actions to the agent:
- Move left/right
- Attack
- Move forward/backward
- Turn left/right

Sources:
- [Dueling Double DQN with PER and fixed-q targets/deadly_corridor.cfg:1-44]()
- [Dueling Double DQN with PER and fixed-q targets/deadly_corridor.wad:1-40]()

## Summary

The Doom implementations in this repository demonstrate how reinforcement learning algorithms can be applied to 3D first-person environments. The key components are:

1. **Environment Setup**: Using VizDoom to create configurable Doom scenarios
2. **State Preprocessing**: Transforming raw visual input into a format suitable for neural networks
3. **Neural Network Architecture**: Using convolutional networks to process visual states
4. **Training Algorithms**: 
   - REINFORCE Monte Carlo Policy Gradients for Health Gathering
   - Dueling Double DQN with PER for Deadly Corridor

These implementations serve as examples of how to apply reinforcement learning to more complex, visually rich environments that require understanding of 3D space and temporal dynamics.

Sources:
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:1-95]()
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:577-595]()

---

