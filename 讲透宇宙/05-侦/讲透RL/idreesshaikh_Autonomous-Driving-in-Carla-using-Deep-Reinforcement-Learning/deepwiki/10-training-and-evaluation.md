<!-- source: DeepWiki mcp.deepwiki.com · repo idreesshaikh/Autonomous-Driving-in-Carla-using-Deep-Reinforcement-Learning · page 10 Training and Evaluation · fetched 2026-12-07 -->

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [continuous_driver.py](continuous_driver.py)
- [discrete_driver.py](discrete_driver.py)
- [parameters.py](parameters.py)
- [poetry/poetry.lock](poetry/poetry.lock)

</details>



This document provides a comprehensive guide on how to train new autonomous driving agents and evaluate their performance within the Carla simulation environment. This page focuses on the practical aspects of model training, performance assessment, and result analysis for both continuous action (PPO) and discrete action (DDQN) reinforcement learning approaches.

For information about the system architecture and components, see [System Architecture](#2). For details on available pre-trained models, see [Pre-trained Models](#9).

## Training Process Overview

The codebase supports training two types of reinforcement learning agents:

1. **Continuous Action Agent (PPO)**: Controls vehicle with continuous steering and throttle values
2. **Discrete Action Agent (DDQN)**: Controls vehicle with discrete action choices

Below is a diagram showing the training pipeline:

```mermaid
flowchart TD
    subgraph "CARLA Environment"
        CARLA["CARLA Simulator"]
        CameraData["Camera Data"]
        RewardData["Reward & Done Signal"]
    end
    
    subgraph "Agent Training Loop"
        VAE["Variational Autoencoder\n(encoder_init.py)"]
        State["Encoded State\n(Latent Vector)"]
        PPOAgent["PPO Agent\n(networks/on_policy/agent.py)"]
        DQNAgent["DQN Agent\n(networks/off_policy/ddqn/agent.py)"]
        ActionSelection["Action Selection"]
        Memory["Experience Memory"]
        PolicyUpdate["Policy Update"]
    end
    
    subgraph "Storage"
        Logs["TensorBoard Logs\n(runs/)"]
        Checkpoints["Checkpoints\n(checkpoints/)"]
    end
    
    CameraData --> VAE
    VAE --> State
    State --> PPOAgent
    State --> DQNAgent
    PPOAgent --> ActionSelection
    DQNAgent --> ActionSelection
    ActionSelection --> CARLA
    CARLA --> CameraData
    CARLA --> RewardData
    RewardData --> Memory
    State --> Memory
    ActionSelection --> Memory
    Memory --> PolicyUpdate
    PolicyUpdate --> PPOAgent
    PolicyUpdate --> DQNAgent
    Memory --> Logs
    PPOAgent --> Checkpoints
    DQNAgent --> Checkpoints
```

Sources: [continuous_driver.py:126-236](), [discrete_driver.py:134-200](), [README.md:52-112]()

## Training a Continuous Action Agent (PPO)

To train a new PPO agent:

1. Start the CARLA simulation server first.
2. Run the training script:
   ```
   python continuous_driver.py --exp-name ppo
   ```
3. This will train a PPO agent with default parameters in Town07. To train in Town02, use:
   ```
   python continuous_driver.py --exp-name ppo --town Town02
   ```

The PPO training process follows these steps:

1. The agent starts with exploration parameters defined in `parameters.py`
2. For each episode:
   - The environment is reset to the starting point
   - The VAE encodes the camera observations into a latent vector
   - The agent selects actions based on its policy
   - The environment executes actions and returns rewards
   - Experiences are collected in memory
   - Every 10 episodes, the agent learns from collected experiences
   - Every 100 episodes, model checkpoints are saved

### Code Flow for PPO Training

```mermaid
sequenceDiagram
    participant Driver as "continuous_driver.py"
    participant Encoder as "encoder_init.py"
    participant Environment as "CarlaEnvironment"
    participant PPO as "PPOAgent"
    participant TensorBoard as "TensorBoard"
    participant Checkpoint as "Checkpoints"
    
    Driver->>Environment: reset()
    Environment-->>Driver: initial_observation
    Driver->>Encoder: process(observation)
    Encoder-->>Driver: encoded_state
    loop For each step in episode
        Driver->>PPO: get_action(encoded_state, train=True)
        PPO-->>Driver: action
        Driver->>Environment: step(action)
        Environment-->>Driver: new_observation, reward, done, info
        Driver->>Encoder: process(new_observation)
        Encoder-->>Driver: encoded_new_state
        Driver->>PPO: store in memory (state, action, reward, done)
        
        alt episode is done
            Driver->>Driver: record metrics (reward, deviation, distance)
        end
    end
    
    alt episode % 10 == 0
        Driver->>PPO: learn()
        PPO-->>PPO: update policy networks
        Driver->>Checkpoint: save checkpoint
    end
    
    alt episode % 5 == 0
        Driver->>TensorBoard: log metrics
    end
```

Sources: [continuous_driver.py:144-226]()

## Training a Discrete Action Agent (DDQN)

To train a DDQN agent:

1. Start the CARLA simulation server.
2. Run the training script:
   ```
   python discrete_driver.py --exp-name ddqn
   ```

DDQN uses a different training approach based on experience replay:

1. First, the replay buffer is filled with random experiences if loading from a checkpoint
2. During training, the agent follows an epsilon-greedy policy
3. Experiences are stored in the replay buffer
4. The network is updated continuously during each step
5. The target network is updated periodically to stabilize learning

### Code Flow for DDQN Training

```mermaid
sequenceDiagram
    participant Driver as "discrete_driver.py"
    participant Encoder as "encoder_init.py"
    participant Environment as "CarlaEnvironment"
    participant DDQN as "DQNAgent"
    participant TensorBoard as "TensorBoard"
    participant Checkpoint as "Checkpoints"
    
    Driver->>Environment: reset()
    Environment-->>Driver: initial_observation
    Driver->>Encoder: process(observation)
    Encoder-->>Driver: encoded_state
    loop For each step in episode
        Driver->>DDQN: get_action(encoded_state)
        DDQN-->>Driver: action
        Driver->>Environment: step(action)
        Environment-->>Driver: new_observation, reward, done, info
        Driver->>Encoder: process(new_observation)
        Encoder-->>Driver: encoded_new_state
        Driver->>DDQN: save_transition(state, action, reward, new_state, done)
        Driver->>DDQN: learn()
        DDQN-->>DDQN: update Q-networks
        
        alt episode is done
            Driver->>Driver: record metrics (reward, deviation, distance)
        end
    end
    
    alt step % 10 == 0
        Driver->>Checkpoint: save_model()
        Driver->>TensorBoard: log metrics
    end
```

Sources: [discrete_driver.py:117-200]()

## Key Training Parameters

The following parameters significantly impact training and can be configured in `parameters.py` or via command line arguments:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `TOTAL_TIMESTEPS` | 2e6 | Total number of timesteps to train for |
| `EPISODE_LENGTH` | 7500 | Maximum length of an episode |
| `ACTION_STD_INIT` | 0.2 | Initial action noise for exploration in PPO |
| `PPO_LEARNING_RATE` | 1e-4 | Learning rate for the PPO algorithm |
| `DQN_LEARNING_RATE` | 1e-4 | Learning rate for the DQN algorithm |
| `EPSILON` | 1.0 | Initial exploration rate for DDQN |
| `EPSILON_DECREMENT` | 1e-5 | Rate at which exploration decreases |
| `GAMMA` | 0.99 | Discount factor for future rewards |
| `POLICY_CLIP` | 0.2 | Clipping parameter for PPO algorithm |
| `LATENT_DIM` | 95 | Dimension of VAE's latent space |

Sources: [parameters.py:1-38](), [continuous_driver.py:20-38](), [discrete_driver.py:21-36]()

## Evaluating Trained Models

### Evaluating a PPO Agent

To evaluate a pre-trained PPO agent:

1. Start the CARLA simulation server.
2. Run the evaluation script:
   ```
   python continuous_driver.py --exp-name ppo --train False
   ```
3. For Town02, add the town parameter:
   ```
   python continuous_driver.py --exp-name ppo --train False --town Town02
   ```

During evaluation:
- The policy network is loaded from saved models
- The agent runs in inference mode (no gradient updates)
- Performance metrics are collected and logged
- No learning occurs during this phase

### Code Flow for PPO Evaluation

```mermaid
sequenceDiagram
    participant Driver as "continuous_driver.py"
    participant Encoder as "encoder_init.py"
    participant Environment as "CarlaEnvironment"
    participant PPO as "PPOAgent"
    participant TensorBoard as "TensorBoard"
    
    Driver->>PPO: load()
    loop For each episode
        Driver->>Environment: reset()
        Environment-->>Driver: initial_observation
        Driver->>Encoder: process(observation)
        Encoder-->>Driver: encoded_state
        loop For each step in episode
            Driver->>PPO: get_action(encoded_state, train=False)
            PPO-->>Driver: action
            Driver->>Environment: step(action)
            Environment-->>Driver: new_observation, reward, done, info
            Driver->>Encoder: process(new_observation)
            Encoder-->>Driver: encoded_new_state
            
            alt episode is done
                break
            end
        end
        Driver->>Driver: record metrics (reward, deviation, distance)
        Driver->>TensorBoard: log metrics
    end
```

Sources: [continuous_driver.py:239-288]()

### Evaluating a DDQN Agent

The DDQN evaluation process follows a similar pattern but is currently in development phase:

1. Start the CARLA simulation server.
2. Run the evaluation script:
   ```
   python discrete_driver.py --exp-name ddqn --train False
   ```

Sources: [discrete_driver.py:202-204]()

## Metrics Collection and Visualization

The system tracks several key metrics during both training and evaluation:

1. **Episodic Reward**: Total reward obtained in each episode
2. **Cumulative Reward**: Running average of rewards across episodes
3. **Episode Length**: Duration of episodes in seconds
4. **Deviation from Center**: Distance the vehicle drifts from lane center
5. **Distance Covered**: Total distance traveled in meters

### Metrics Collection Process

```mermaid
flowchart TD
    subgraph "Environment Interactions"
        Action["Agent Action"]
        Step["Environment Step\n(environment.py)"]
        Reward["Reward Calculation"]
        NextState["Next State"]
    end
    
    subgraph "Metrics Collection"
        EpisodeReward["Episode Reward\nAccumulation"]
        DeviationMetric["Lane Deviation\nCalculation"]
        DistanceMetric["Distance Covered\nCalculation"]
        EpisodeLength["Episode Length\nTracking"]
    end
    
    subgraph "Metrics Storage"
        MemoryBuffer["In-Memory Buffers\n(scores, episodic_length)"]
        TensorBoard["TensorBoard\nLogging"]
        CheckpointMetadata["Checkpoint\nMetadata"]
    end
    
    Action --> Step
    Step --> Reward
    Step --> NextState
    
    Reward --> EpisodeReward
    Step --> DeviationMetric
    Step --> DistanceMetric
    Step --> EpisodeLength
    
    EpisodeReward --> MemoryBuffer
    DeviationMetric --> MemoryBuffer
    DistanceMetric --> MemoryBuffer
    EpisodeLength --> MemoryBuffer
    
    MemoryBuffer --> TensorBoard
    MemoryBuffer --> CheckpointMetadata
```

Sources: [continuous_driver.py:185-226](), [discrete_driver.py:168-199]()

### Visualizing Training Progress

To view training progress:

1. Navigate to the project directory
2. Run TensorBoard:
   ```
   tensorboard --logdir runs/
   ```
3. Open your browser at `http://localhost:6006/`

TensorBoard provides visualizations of all tracked metrics, allowing you to compare different training runs and parameter settings.

Sources: [README.md:138-142](), [continuous_driver.py:210-222](), [discrete_driver.py:189-195]()

## Checkpoint Management

During training, the system creates checkpoints to save progress and allow for resuming training later.

### PPO Checkpoints

PPO checkpoints are saved in two forms:
1. Model weights at `checkpoints/PPO/<town>/`
2. Metadata at `checkpoints/PPO/<town>/checkpoint_ppo_<number>.pickle`

The metadata includes:
- Cumulative score
- Current episode number
- Current timestep
- Current action standard deviation

### DDQN Checkpoints

DDQN checkpoints are saved in:
1. Model weights at `checkpoints/DDQN/<town>/`
2. Metadata at `checkpoints/DDQN/<town>/checkpoint_ddqn.pickle`

The metadata includes:
- Cumulative score
- Current epsilon value
- Current epoch number

### Resuming Training from Checkpoints

To resume training from the latest checkpoint:

1. For PPO:
   ```
   python continuous_driver.py --exp-name ppo --load-checkpoint True
   ```

2. For DDQN:
   ```
   python discrete_driver.py --exp-name ddqn --load-checkpoint True
   ```

Sources: [continuous_driver.py:125-143](), [continuous_driver.py:198-207](), [continuous_driver.py:228-235](), [discrete_driver.py:84-92](), [discrete_driver.py:184-187]()

## Training and Evaluation Code Architecture

The following diagram shows the relationships between key code components involved in training and evaluation:

```mermaid
classDiagram
    class continuous_driver{
        +parse_args()
        +runner()
        +boolean_string()
    }
    
    class discrete_driver{
        +parse_args()
        +runner()
    }
    
    class encoder_init{
        +EncodeState.process()
    }
    
    class PPOAgent{
        +get_action()
        +learn()
        +save()
        +load()
        +chkpt_save()
        +decay_action_std()
    }
    
    class DQNAgent{
        +get_action()
        +learn()
        +save_model()
        +load_model()
        +save_transition()
    }
    
    class CarlaEnvironment{
        +reset()
        +step()
        +create_pedestrians()
        +set_other_vehicles()
    }
    
    class parameters{
        +TOTAL_TIMESTEPS
        +EPISODE_LENGTH
        +ACTION_STD_INIT
        +PPO_LEARNING_RATE
        +GAMMA
        +EPSILON
    }
    
    continuous_driver --> PPOAgent : uses
    continuous_driver --> encoder_init : uses
    continuous_driver --> CarlaEnvironment : uses
    continuous_driver --> parameters : imports
    
    discrete_driver --> DQNAgent : uses
    discrete_driver --> encoder_init : uses
    discrete_driver --> CarlaEnvironment : uses
    discrete_driver --> parameters : imports
```

Sources: [continuous_driver.py:1-302](), [discrete_driver.py:1-218](), [parameters.py:1-38]()

## Performance Considerations

When training models, consider the following factors that may affect performance:

1. **Hardware Requirements**: 
   - The CARLA simulator is computationally intensive
   - A dedicated GPU is recommended for reasonable training times
   - For PPO training, at least 8GB of GPU memory is recommended

2. **Training Duration**:
   - The default setting trains for 2 million timesteps
   - This can take several days depending on hardware
   - Progress can be monitored in real-time via TensorBoard

3. **Hyperparameter Tuning**:
   - `ACTION_STD_INIT`: Higher values encourage more exploration
   - `EPSILON` and `EPSILON_DECREMENT`: Control exploration in DDQN
   - `PPO_LEARNING_RATE` and `DQN_LEARNING_RATE`: Adjust based on convergence behavior

Sources: [parameters.py:1-38](), [continuous_driver.py:91-94](), [continuous_driver.py:57-58]()

## Common Issues and Troubleshooting

1. **CARLA Connection Issues**:
   - Ensure CARLA server is running before launching training scripts
   - Check port settings if you're running multiple CARLA instances

2. **Memory Errors**:
   - If you encounter out-of-memory errors, try reducing batch sizes
   - For extended training sessions, monitor GPU memory usage

3. **Training Instability**:
   - If rewards are highly variable, consider adjusting reward scaling
   - For PPO, reducing `ACTION_STD_INIT` may help stabilize learning
   - For DDQN, a slower epsilon decay (smaller `EPSILON_DECREMENT`) might help

Sources: [continuous_driver.py:105-111](), [continuous_driver.py:170-171]()

---

