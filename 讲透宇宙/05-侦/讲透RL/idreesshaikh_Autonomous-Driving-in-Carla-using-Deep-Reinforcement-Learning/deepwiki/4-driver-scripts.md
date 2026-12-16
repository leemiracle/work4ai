<!-- source: DeepWiki mcp.deepwiki.com · repo idreesshaikh/Autonomous-Driving-in-Carla-using-Deep-Reinforcement-Learning · page 4 Driver Scripts · fetched 2026-12-07 -->

# Driver Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [continuous_driver.py](continuous_driver.py)
- [discrete_driver.py](discrete_driver.py)
- [parameters.py](parameters.py)
- [poetry/poetry.lock](poetry/poetry.lock)

</details>



The Driver Scripts are the entry points to the autonomous driving system, providing command-line interfaces to train and test reinforcement learning agents in the CARLA simulator. This document explains how these scripts work, their command-line parameters, and their execution flows.

For specific details about the autonomous driving pipeline configurations, see [VAE + PPO Pipeline](#2.1) and [DDQN Pipeline](#2.2). For information about the simulation environment configuration, see [Simulation Environment](#5).

## Overview

The codebase contains two main driver scripts:

1. `continuous_driver.py` - For training/testing agents with continuous action spaces using Proximal Policy Optimization (PPO)
2. `discrete_driver.py` - For training/testing agents with discrete action spaces using Dueling Deep Q-Network (DDQN)

These scripts handle:
- Parsing command-line arguments
- Setting up the CARLA simulation environment
- Initializing the reinforcement learning agents
- Running the training/testing loops
- Logging metrics via TensorBoard
- Saving model checkpoints

## Command-Line Arguments

Both driver scripts use `argparse` to provide a flexible command-line interface with similar parameters. Below is a table of the common parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--exp-name` | Name of the experiment (`ppo` or `ddqn`) | - |
| `--env-name` | Name of the simulation environment | `carla` |
| `--learning-rate` | Learning rate for the optimizer | PPO: 1e-4, DDQN: 1e-4 |
| `--seed` | Random seed for reproducibility | 0 |
| `--town` | CARLA town to use | `Town07` |
| `--train` | Whether to train or test | `True` |
| `--load-checkpoint` | Whether to load a pretrained model | `False` |
| `--cuda` | Whether to use CUDA for GPU acceleration | `True` |

Additional script-specific parameters:

**continuous_driver.py:**
- `--total-timesteps` - Total timesteps for training (default: 2e6)
- `--action-std-init` - Initial exploration noise (default: 0.2)
- `--test-timesteps` - Timesteps for testing (default: 5e4)
- `--episode-length` - Maximum timesteps in an episode (default: 7500)

**discrete_driver.py:**
- `--total-episodes` - Total episodes for training (default: 1000)

Sources: [continuous_driver.py:20-38](), [discrete_driver.py:21-36](), [parameters.py:31-37]()

## Driver Scripts Workflow

### Common Workflow

Both driver scripts follow a similar high-level workflow:

```mermaid
flowchart TB
    Start["Start"] --> ParseArgs["Parse Command-Line Arguments"]
    ParseArgs --> SetupEnv["Setup Environment<br>(Seeding, Logging)"]
    SetupEnv --> Connect["Connect to CARLA Simulator"]
    Connect --> InitEnv["Initialize CarlaEnvironment"]
    InitEnv --> InitEncoder["Initialize VAE Encoder"]
    
    subgraph TrainingLoop["Training/Testing Loop"]
        Reset["Reset Environment"] --> GetState["Get State Observation"]
        GetState --> EncodeState["Encode State with VAE"]
        EncodeState --> SelectAction["Select Action<br>(Agent Policy)"]
        SelectAction --> Step["Take Step in Environment"]
        Step --> GetReward["Get Reward & Next State"]
        GetReward --> UpdateAgent["Update Agent<br>(if training)"]
        UpdateAgent --> LogMetrics["Log Metrics<br>(every N episodes)"]
        LogMetrics --> SaveCheckpoint["Save Checkpoint<br>(every M episodes)"]
        SaveCheckpoint --> CheckDone{"Episode Done?"}
        CheckDone -->|No| EncodeState
        CheckDone -->|Yes| Reset
    end
    
    InitEncoder --> TrainingChoice{"Training or Testing?"}
    TrainingChoice -->|Training| InitAgent["Initialize Agent<br>(PPO or DDQN)"]
    TrainingChoice -->|Testing| LoadAgent["Load Pretrained Agent"]
    
    InitAgent --> TrainingLoop
    LoadAgent --> TrainingLoop
    
    TrainingLoop --> Exit["Exit"]
```

Sources: [continuous_driver.py:47-292](), [discrete_driver.py:40-207]()

## Continuous Action Space (PPO)

The `continuous_driver.py` script manages the training and testing of an autonomous driving agent that uses continuous action spaces through the PPO algorithm. This approach is better suited for control tasks requiring precise, continuous adjustments like steering angles and acceleration values.

### PPO Driver Architecture

```mermaid
graph TB
    subgraph "PPO Driver Components"
        Runner["runner()"] --> ParseArgs["parse_args()"]
        Runner --> Setup["Setup environments and logging"]
        Runner --> Connection["Client connection to CARLA"]
        Runner --> Environment["Initialize CarlaEnvironment"]
        Runner --> Encoder["Initialize VAE Encoder"]
        Runner --> PPOAgent["Initialize PPO agent with parameters:
        - learning_rate
        - action_std_init"]
        
        subgraph "Training Loop"
            Reset["env.reset()"] --> Obs["Get observation"]
            Obs --> Encode["encode.process(observation)"]
            Encode --> GetAction["agent.get_action(observation)"]
            GetAction --> Step["env.step(action)"]
            Step --> RewardCalc["Calculate rewards"]
            RewardCalc --> Memory["Store in agent memory"]
            Memory --> Learn["agent.learn() (every 10 episodes)"]
            Learn --> Checkpoint["Save checkpoint (every 10 episodes)"]
            Checkpoint --> TensorBoard["Write metrics to TensorBoard"]
            TensorBoard --> DecayNoise["Decay exploration noise"]
            DecayNoise --> NextEpisode["Next episode"]
            NextEpisode --> Reset
        end
        
        PPOAgent --> Training{"Train or Test?"}
        Training -->|Train| "Training Loop"
        Training -->|Test| TestLoop["Test Loop (similar to train but without learning)"]
    end
```

### Key Components in Continuous Driver

1. **Runner Function**: Entry point that orchestrates the entire training/testing process 
2. **PPO Agent**: Implements the PPO algorithm with continuous action space
3. **Action Standard Deviation**: Decays over time to transition from exploration to exploitation
4. **Checkpointing**: Saves model state and training progress regularly
5. **TensorBoard Logging**: Records performance metrics like rewards, episode lengths, and deviations

### Execution Flow

The continuous driver execution follows this flow:
1. Parse command-line arguments
2. Set up the environment (seeding, logging)
3. Connect to CARLA and initialize the environment
4. Initialize the VAE encoder for state representation
5. Initialize or load the PPO agent
6. Enter the training or testing loop
7. During training:
   - Reset the environment
   - For each timestep in an episode:
     - Get the observation and encode it
     - Select an action using the policy
     - Take a step in the environment
     - Store the reward and done signal
     - Update the timestep counter
   - Update the policy periodically (every 10 episodes)
   - Save checkpoints periodically
   - Log metrics to TensorBoard

Sources: [continuous_driver.py:47-292]()

## Discrete Action Space (DDQN)

The `discrete_driver.py` script manages the training and testing of an autonomous driving agent that uses discrete action spaces through the DDQN algorithm. This approach simplifies the action selection to a finite set of possible actions, making it suitable for tasks that can be effectively solved with discretized controls.

### DDQN Driver Architecture

```mermaid
graph TB
    subgraph "DDQN Driver Components"
        Runner["runner()"] --> ParseArgs["parse_args()"]
        Runner --> Setup["Setup environments and logging"]
        Runner --> Agent["Initialize DQNAgent with n_actions=7"]
        Runner --> Connection["Client connection to CARLA"]
        Runner --> Environment["Initialize CarlaEnvironment<br>(continuous_action=False)"]
        Runner --> Encoder["Initialize VAE Encoder"]
        
        subgraph "Memory Initialization"
            MemCheck["Check if memory needs initialization"]
            MemCheck -->|Yes| FillMem["Fill replay buffer with random actions"]
            MemCheck -->|No| SkipFill["Skip memory filling"]
        end
        
        subgraph "Training Loop"
            Reset["env.reset()"] --> Obs["Get observation"]
            Obs --> Encode["encode.process(observation)"]
            Encode --> GetAction["agent.get_action(observation)"]
            GetAction --> Step["env.step(action)"]
            Step --> RewardCalc["Calculate rewards"]
            RewardCalc --> Memory["Save transition to replay buffer"]
            Memory --> Learn["agent.learn()"]
            Learn --> NextStep["Next step"]
            NextStep --> CheckDone{"Episode done?"}
            CheckDone -->|No| Encode
            CheckDone -->|Yes| NextEpisode["Next episode"]
            NextEpisode --> SaveModel["Save model (every 10 episodes)"]
            SaveModel --> TensorBoard["Write metrics to TensorBoard"]
            TensorBoard --> Reset
        end
        
        Agent --> LoadCheck{"Load checkpoint?"}
        LoadCheck -->|Yes| LoadModel["Load pretrained model"]
        LoadCheck -->|No| SkipLoad["Use new model"]
        
        LoadModel --> MemCheck
        SkipLoad --> MemCheck
        
        MemCheck --> TrainCheck{"Train or Test?"}
        TrainCheck -->|Train| "Training Loop"
        TrainCheck -->|Test| Exit["Exit (test not implemented in code)"]
    end
```

### Key Components in Discrete Driver

1. **Runner Function**: Entry point that orchestrates the entire training/testing process
2. **DQN Agent**: Implements the DDQN algorithm with 7 discrete actions
3. **Replay Buffer**: Stores transitions for experience replay
4. **Epsilon Decay**: Exploration parameter that decreases over time
5. **TensorBoard Logging**: Records performance metrics

### Execution Flow

The discrete driver execution follows this flow:
1. Parse command-line arguments
2. Set up the environment (seeding, logging)
3. Initialize the DDQN agent
4. Connect to CARLA and initialize the environment
5. Initialize the VAE encoder for state representation
6. If loading a checkpoint, fill the replay buffer with random transitions
7. Enter the training loop
8. During training:
   - Reset the environment
   - While the episode is not done:
     - Get the observation and encode it
     - Select an action using epsilon-greedy policy
     - Take a step in the environment
     - Store the transition in the replay buffer
     - Update the Q-network
   - Save model periodically (every 10 episodes)
   - Log metrics to TensorBoard

Sources: [discrete_driver.py:40-207]()

## Parameters Configuration

The system's hyperparameters are defined in `parameters.py` and can be overridden via command-line arguments. Below are the key parameters for both PPO and DDQN implementations:

### PPO Parameters
```
EPISODE_LENGTH = 7500
TOTAL_TIMESTEPS = 2e6
ACTION_STD_INIT = 0.2
TEST_TIMESTEPS = 5e4
PPO_LEARNING_RATE = 1e-4
POLICY_CLIP = 0.2
```

### DDQN Parameters
```
DQN_LEARNING_RATE = 0.0001
EPSILON = 1.00
EPSILON_END = 0.05
EPSILON_DECREMENT = 0.00001
REPLACE_NETWORK = 5
```

### Common Parameters
```
MODEL_LOAD = False
SEED = 0
BATCH_SIZE = 1
IM_WIDTH = 160
IM_HEIGHT = 80
GAMMA = 0.99
MEMORY_SIZE = 5000
EPISODES = 1000
LATENT_DIM = 95
```

Sources: [parameters.py:1-38]()

## TensorBoard Integration

Both drivers extensively use TensorBoard for tracking metrics. The logged metrics include:

1. **Episodic Reward**: Reward earned in each episode
2. **Cumulative Reward**: Average reward across all episodes
3. **Episode Length**: Duration of each episode in seconds
4. **Deviation from Center**: How far the vehicle deviates from the center of the lane
5. **Distance Covered**: Distance traveled during episodes in meters

For DDQN, additional metrics include:
- **Epsilon**: The current value of the exploration parameter

For PPO, additional metrics include:
- **Action Standard Deviation**: The current exploration noise value

The TensorBoard logs are saved in the `runs/` directory with experiment-specific subdirectories.

Sources: [continuous_driver.py:210-226](), [discrete_driver.py:189-195]()

## Running the Driver Scripts

To start training with PPO (continuous action space):
```
python continuous_driver.py --exp-name ppo --town Town07 --train True
```

To test a pre-trained PPO model:
```
python continuous_driver.py --exp-name ppo --town Town07 --train False --load-checkpoint True
```

To start training with DDQN (discrete action space):
```
python discrete_driver.py --exp-name ddqn --town Town07
```

Note that the discrete driver doesn't fully implement the testing functionality in the provided code.

Sources: [continuous_driver.py:295-301](), [discrete_driver.py:210-217]()

---

