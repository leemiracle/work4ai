<!-- source: DeepWiki mcp.deepwiki.com · repo idreesshaikh/Autonomous-Driving-in-Carla-using-Deep-Reinforcement-Learning · page 8 Hyperparameters · fetched 2026-12-07 -->

# Hyperparameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [parameters.py](parameters.py)
- [poetry/poetry.lock](poetry/poetry.lock)

</details>



This page documents all configurable hyperparameters in the autonomous driving system and explains their effects on training and performance. These parameters control the behavior of the reinforcement learning algorithms, neural network architectures, and simulation settings. For information about the system architecture, see [System Architecture](#2).

## Overview of Hyperparameter Organization

The system's hyperparameters are centralized in a single file for easy configuration and are organized into logical groups based on their functionality.

```mermaid
graph TD
    subgraph "General Parameters"
        MODEL_LOAD["MODEL_LOAD<br>Load pre-trained model?"]
        SEED["SEED<br>Random seed"]
        BATCH_SIZE["BATCH_SIZE<br>Training batch size"]
        IM_WIDTH["IM_WIDTH<br>Image width"]
        IM_HEIGHT["IM_HEIGHT<br>Image height"]
        GAMMA["GAMMA<br>Discount factor"]
        MEMORY_SIZE["MEMORY_SIZE<br>Replay buffer size"]
        EPISODES["EPISODES<br>Number of episodes"]
    end

    subgraph "VAE Parameters"
        LATENT_DIM["LATENT_DIM<br>Dimension of latent space"]
    end

    subgraph "Dueling DQN Parameters"
        DQN_LEARNING_RATE["DQN_LEARNING_RATE<br>Learning rate"]
        EPSILON["EPSILON<br>Starting exploration rate"]
        EPSILON_END["EPSILON_END<br>Final exploration rate"]
        EPSILON_DECREMENT["EPSILON_DECREMENT<br>Exploration decay rate"]
        REPLACE_NETWORK["REPLACE_NETWORK<br>Target network update frequency"]
        DQN_CHECKPOINT_DIR["DQN_CHECKPOINT_DIR<br>Model checkpoint directory"]
        MODEL_ONLINE["MODEL_ONLINE<br>Online network filename"]
        MODEL_TARGET["MODEL_TARGET<br>Target network filename"]
    end

    subgraph "PPO Parameters"
        EPISODE_LENGTH["EPISODE_LENGTH<br>Max steps per episode"]
        TOTAL_TIMESTEPS["TOTAL_TIMESTEPS<br>Total training steps"]
        ACTION_STD_INIT["ACTION_STD_INIT<br>Initial action std dev"]
        TEST_TIMESTEPS["TEST_TIMESTEPS<br>Test environment steps"]
        PPO_LEARNING_RATE["PPO_LEARNING_RATE<br>Learning rate"]
        PPO_CHECKPOINT_DIR["PPO_CHECKPOINT_DIR<br>Model checkpoint directory"]
        POLICY_CLIP["POLICY_CLIP<br>Policy clipping parameter"]
    end

    ALGO_SELECTION["Algorithm Selection"]
    ALGO_SELECTION --> DQN_PARAMS
    ALGO_SELECTION --> PPO_PARAMS
    
    subgraph "Parameter Categories"
        GEN_PARAMS["General Parameters"]
        VAE_PARAMS["VAE Parameters"]
        DQN_PARAMS["DDQN Parameters"]
        PPO_PARAMS["PPO Parameters"]
    end
```

Sources: [parameters.py:1-38]()

## Parameter Relationships with System Components

The following diagram illustrates how hyperparameters connect to different components of the system:

```mermaid
flowchart TD
    subgraph "Hyperparameters"
        direction TB
        GP["General Parameters"]
        VP["VAE Parameters"]
        DP["DDQN Parameters"]
        PP["PPO Parameters"]
    end

    subgraph "System Components"
        direction TB
        VAE["Variational Autoencoder<br>(autoencoder/vae.py)"]
        DQN["Dueling DQN<br>(networks/off_policy/ddqn/)"]
        PPO["PPO Agent<br>(networks/on_policy/ppo/)"]
        SIM["Simulation Environment<br>(simulation/environment.py)"]
    end

    GP -->|"IM_WIDTH, IM_HEIGHT"| VAE
    GP -->|"GAMMA, MEMORY_SIZE"| DQN
    GP -->|"GAMMA, BATCH_SIZE"| PPO
    GP -->|"EPISODES"| SIM
    
    VP -->|"LATENT_DIM"| VAE
    
    DP -->|"EPSILON, LEARNING_RATE"| DQN
    
    PP -->|"ACTION_STD_INIT, POLICY_CLIP"| PPO
    
    VAE --> SIM
    DQN --> SIM
    PPO --> SIM
```

Sources: [parameters.py:1-38]()

## General Hyperparameters

These parameters affect the overall system behavior regardless of the specific reinforcement learning algorithm being used.

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `MODEL_LOAD` | `False` | Whether to load a pre-trained model or train from scratch |
| `SEED` | `0` | Random seed for reproducibility |
| `BATCH_SIZE` | `1` | Number of samples processed in one forward/backward pass |
| `IM_WIDTH` | `160` | Width of input images in pixels |
| `IM_HEIGHT` | `80` | Height of input images in pixels |
| `GAMMA` | `0.99` | Discount factor for future rewards |
| `MEMORY_SIZE` | `5000` | Size of experience replay buffer |
| `EPISODES` | `1000` | Total number of training episodes |

Sources: [parameters.py:7-14]()

### Input Image Dimensions

The `IM_WIDTH` and `IM_HEIGHT` parameters define the size of images captured from the CARLA simulator that are fed into the VAE. These dimensions represent a balance between computational efficiency and sufficient visual information. A larger image provides more detailed information but requires more processing time and memory.

Sources: [parameters.py:10-11]()

### Reinforcement Learning Common Parameters

The `GAMMA` parameter (discount factor) determines how much the agent values future rewards compared to immediate rewards. A value closer to 1 means the agent considers long-term rewards more important. The `EPISODES` parameter sets the total number of training episodes to run.

Sources: [parameters.py:12-14]()

## VAE Hyperparameters

The Variational Autoencoder (VAE) is used to encode high-dimensional visual inputs into a lower-dimensional latent representation that can be processed more efficiently by the reinforcement learning algorithms.

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `LATENT_DIM` | `95` | Dimension of the bottleneck in the VAE |

Sources: [parameters.py:16-17]()

The `LATENT_DIM` parameter controls the size of the latent space in the VAE. This represents a compressed representation of the input images and directly affects:

1. The amount of information preserved from the original images
2. The computational complexity of downstream processing
3. The learning capacity of the reinforcement learning algorithms

A larger latent dimension preserves more information but increases computational requirements.

## Dueling DQN Hyperparameters

These parameters specifically control the behavior of the Dueling Deep Q-Network algorithm, which is used for discrete action spaces.

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `DQN_LEARNING_RATE` | `0.0001` | Learning rate for the DQN optimizer |
| `EPSILON` | `1.00` | Initial exploration rate for epsilon-greedy policy |
| `EPSILON_END` | `0.05` | Final exploration rate after decay |
| `EPSILON_DECREMENT` | `0.00001` | Rate at which epsilon decays |
| `REPLACE_NETWORK` | `5` | Frequency of target network updates (episodes) |
| `DQN_CHECKPOINT_DIR` | `'preTrained_models/ddqn'` | Directory for model checkpoints |
| `MODEL_ONLINE` | `'carla_dueling_dqn_online.pth'` | Filename for online network |
| `MODEL_TARGET` | `'carla_dueling_dqn_target.pth'` | Filename for target network |

Sources: [parameters.py:19-28]()

### Exploration vs. Exploitation

The exploration parameters control how the agent balances exploring new actions versus exploiting known good actions:

```mermaid
graph LR
    START["Start Training<br>EPSILON = 1.0"]
    MID["Mid Training<br>EPSILON decreasing"]
    END["End Training<br>EPSILON = 0.05"]
    
    START -->|"Mostly random actions<br>High exploration"| MID
    MID -->|"Gradually rely more on<br>learned values"| END
    END -->|"Mostly exploit learned policy<br>Limited exploration"| TRAINED["Trained Agent"]
    
    DECREMENT["EPSILON_DECREMENT<br>controls decay speed"]
    DECREMENT -.- MID
```

Sources: [parameters.py:21-23]()

### Network Update Mechanism

The `REPLACE_NETWORK` parameter determines how often the target network is updated with the weights from the online network. This plays a critical role in stabilizing the training process.

Sources: [parameters.py:25]()

## PPO Hyperparameters

These parameters control the Proximal Policy Optimization algorithm, which is used for continuous action spaces.

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `EPISODE_LENGTH` | `7500` | Maximum steps per training episode |
| `TOTAL_TIMESTEPS` | `2e6` | Total environment steps for training |
| `ACTION_STD_INIT` | `0.2` | Initial standard deviation for action distribution |
| `TEST_TIMESTEPS` | `5e4` | Number of steps for testing |
| `PPO_LEARNING_RATE` | `1e-4` | Learning rate for PPO optimizer |
| `PPO_CHECKPOINT_DIR` | `'preTrained_models/ppo/'` | Directory for model checkpoints |
| `POLICY_CLIP` | `0.2` | Clipping parameter for PPO objective |

Sources: [parameters.py:31-38]()

### PPO-Specific Mechanisms

```mermaid
flowchart LR
    subgraph "PPO Training Loop"
        direction LR
        COLLECT["Collect Experience<br>EPISODE_LENGTH steps"]
        OPTIMIZE["Optimize Policy<br>using PPO objective"]
        UPDATE["Update Policy<br>with new parameters"]
    end
    
    COLLECT --> OPTIMIZE
    OPTIMIZE --> UPDATE
    UPDATE --> COLLECT
    
    CLIP["POLICY_CLIP = 0.2<br>Limits policy updates"]
    STD["ACTION_STD_INIT = 0.2<br>Controls exploration"]
    
    CLIP -.- OPTIMIZE
    STD -.- COLLECT
```

Sources: [parameters.py:31-38]()

The `POLICY_CLIP` parameter is central to the PPO algorithm as it limits how much the policy can change in a single update, preventing destabilizing large policy shifts. The `ACTION_STD_INIT` parameter controls the initial standard deviation of the action distribution, affecting how exploratory the agent is at the beginning of training.

## Relationships Between Algorithms and Their Hyperparameters

The following diagram shows how the choice of algorithm (DDQN or PPO) determines which set of hyperparameters is used:

```mermaid
flowchart TD
    START["Start Training"] --> CHOICE{"Action Space Type?"}
    
    CHOICE -->|"Discrete Actions"| DDQN["Dueling DQN"]
    CHOICE -->|"Continuous Actions"| PPO["Proximal Policy Optimization"]
    
    subgraph "DDQN Parameters"
        DQN_LR["DQN_LEARNING_RATE = 0.0001"]
        EPSILON_START["EPSILON = 1.0"]
        EPSILON_END_VAL["EPSILON_END = 0.05"]
        EPSILON_DEC["EPSILON_DECREMENT = 0.00001"]
        REPLACE["REPLACE_NETWORK = 5"]
    end
    
    subgraph "PPO Parameters"
        PPO_LR["PPO_LEARNING_RATE = 1e-4"]
        EP_LEN["EPISODE_LENGTH = 7500"]
        TOTAL["TOTAL_TIMESTEPS = 2e6"]
        ACTION_STD["ACTION_STD_INIT = 0.2"]
        POLICY_CLIP_VAL["POLICY_CLIP = 0.2"]
    end
    
    DDQN --> DQN_LR
    DDQN --> EPSILON_START
    DDQN --> EPSILON_END_VAL
    DDQN --> EPSILON_DEC
    DDQN --> REPLACE
    
    PPO --> PPO_LR
    PPO --> EP_LEN
    PPO --> TOTAL
    PPO --> ACTION_STD
    PPO --> POLICY_CLIP_VAL
    
    VAE["VAE<br>LATENT_DIM = 95"]
    
    DDQN --> VAE
    PPO --> VAE
```

Sources: [parameters.py:1-38]()

## Parameter Tuning Guidelines

When modifying hyperparameters to improve performance, consider the following guidelines:

### General Guidelines

- **Start with defaults**: Begin with the default values provided in the repository as they've been tested in the CARLA environment
- **Change one at a time**: Modify only one parameter at a time to understand its effect
- **Monitor performance**: Use tensorboard logs to track changes in performance

### For Image Dimensions (`IM_WIDTH`, `IM_HEIGHT`)

- Increasing dimensions may improve perception capabilities but will increase computational load
- Try maintaining the aspect ratio when modifying these values

### For VAE Latent Dimension (`LATENT_DIM`)

- A larger latent dimension preserves more information but increases computational requirements
- Too small: may lose important visual features
- Too large: may increase training time without significant performance gains

### For DQN Parameters

- **Learning Rate**: Start with small changes (e.g., factors of 2 or 0.5)
- **Epsilon Decay**: Slower decay (smaller `EPSILON_DECREMENT`) means more exploration
- **Network Update Frequency**: More frequent updates (smaller `REPLACE_NETWORK`) can lead to instability; less frequent updates may slow learning

### For PPO Parameters

- **Policy Clip**: Values between 0.1 and 0.3 work well for most cases
- **Action Standard Deviation**: Higher values increase exploration but may make learning more difficult
- **Episode Length**: Should be sufficient to complete meaningful tasks in the environment

## Conclusion

The hyperparameters in this system provide extensive control over the training process and agent behavior. They are organized to clearly separate general parameters from algorithm-specific ones. When modifying these parameters, it's important to understand their effects on the system and to make changes systematically while monitoring performance.

For more information about the specific reinforcement learning algorithms, see [Reinforcement Learning Agents](#6).

Sources: [parameters.py:1-38]()

---

