<!-- source: DeepWiki mcp.deepwiki.com · repo kaymen99/Robot-arm-control-with-RL · page 8 Technical Reference · fetched 2026-12-07 -->

# Technical Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agents/ddpg.py](agents/ddpg.py)
- [agents/td3.py](agents/td3.py)
- [main.py](main.py)
- [replay_memory/ReplayBuffer.py](replay_memory/ReplayBuffer.py)
- [training/ddpg_her.py](training/ddpg_her.py)
- [training/td3_her_training.py](training/td3_her_training.py)
- [utils/HER.py](utils/HER.py)
- [utils/networks.py](utils/networks.py)

</details>



This document provides comprehensive API documentation and technical implementation details for the robot arm control system using reinforcement learning algorithms. It covers all classes, methods, hyperparameters, and technical specifications for the DDPG and TD3 agents, neural network architectures, replay buffer, and HER implementation.

For high-level system overview and conceptual explanations, see [Overview](#1). For training procedures and usage examples, see [Training](#6). For evaluation and demonstration instructions, see [Evaluation and Demo](#7).

## System Architecture

The system consists of five main components that work together to implement reinforcement learning for robotic arm control:

```mermaid
graph TB
    subgraph "Core Components"
        ActorNetwork["ActorNetwork"]
        CriticNetwork["CriticNetwork"]
        TD3Agent["TD3Agent"]
        DDPGAgent["DDPGAgent"]
        ReplayBuffer["ReplayBuffer"]
        HER["her_augmentation()"]
    end
    
    subgraph "Training Scripts"
        DDPG_Training["ddpg_her.py"]
        TD3_Training["td3_her_training.py"]
    end
    
    subgraph "Evaluation"
        MainDemo["main.py"]
    end
    
    subgraph "Environment"
        PandaReach["PandaReach-v3"]
    end
    
    TD3Agent --> ActorNetwork
    TD3Agent --> CriticNetwork
    DDPGAgent --> ActorNetwork
    DDPGAgent --> CriticNetwork
    
    TD3Agent --> ReplayBuffer
    DDPGAgent --> ReplayBuffer
    
    DDPG_Training --> DDPGAgent
    TD3_Training --> TD3Agent
    MainDemo --> DDPGAgent
    
    DDPG_Training --> HER
    TD3_Training --> HER
    HER --> ReplayBuffer
    
    DDPG_Training --> PandaReach
    TD3_Training --> PandaReach
    MainDemo --> PandaReach
```

**Sources:** [utils/networks.py:1-47](), [agents/td3.py:1-236](), [agents/ddpg.py:1-144](), [replay_memory/ReplayBuffer.py:1-34](), [utils/HER.py:1-25]()

## Neural Network Architecture

### ActorNetwork

The `ActorNetwork` class implements the policy network that maps states to continuous actions.

```mermaid
graph TB
    subgraph "ActorNetwork Architecture"
        Input["Input State<br/>(observation + achieved_goal + desired_goal)"]
        Layer1["Dense(512, relu)<br/>self.layer1"]
        Layer2["Dense(256, relu)<br/>self.layer2"]
        Layer3["Dense(256, relu)<br/>self.layer3"]
        Output["Dense(n_actions, tanh)<br/>self.pi"]
    end
    
    Input --> Layer1
    Layer1 --> Layer2
    Layer2 --> Layer3
    Layer3 --> Output
```

#### Constructor Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `n_actions` | int | Number of continuous actions (7 for PandaReach) |
| `name` | str | Network name for checkpoint file |
| `model` | str | Model type ("TD3" or "ddpg") |
| `checkpoints_dir` | str | Directory for saving weights (default: "ckp/") |

#### Methods

- `call(state)`: Forward pass through the network
  - **Parameters:** `state` (tf.Tensor) - Input state tensor
  - **Returns:** `pi` (tf.Tensor) - Action values in range [-1, 1]

**Sources:** [utils/networks.py:6-25]()

### CriticNetwork

The `CriticNetwork` class implements the value network that estimates Q-values for state-action pairs.

```mermaid
graph TB
    subgraph "CriticNetwork Architecture"
        StateInput["State Input"]
        ActionInput["Action Input"]
        Concat["tf.concat([state, action], axis=1)"]
        Layer1["Dense(512, relu)<br/>self.layer1"]
        Layer2["Dense(256, relu)<br/>self.layer2"]
        Layer3["Dense(256, relu)<br/>self.layer3"]
        Output["Dense(1, linear)<br/>self.q"]
    end
    
    StateInput --> Concat
    ActionInput --> Concat
    Concat --> Layer1
    Layer1 --> Layer2
    Layer2 --> Layer3
    Layer3 --> Output
```

#### Constructor Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | str | Network name for checkpoint file |
| `model` | str | Model type ("TD3" or "ddpg") |
| `checkpoints_dir` | str | Directory for saving weights (default: "ckp/") |

#### Methods

- `call(state, action)`: Forward pass through the network
  - **Parameters:** `state` (tf.Tensor), `action` (tf.Tensor)
  - **Returns:** `q` (tf.Tensor) - Q-value estimate

**Sources:** [utils/networks.py:27-46]()

## Agent Implementations

### TD3Agent

The `TD3Agent` class implements the Twin Delayed Deep Deterministic Policy Gradient algorithm with the following enhancements over DDPG:

```mermaid
graph TB
    subgraph "TD3Agent Networks"
        Actor["actor<br/>ActorNetwork"]
        Critic1["critic_1<br/>CriticNetwork"]
        Critic2["critic_2<br/>CriticNetwork"]
        TargetActor["target_actor<br/>ActorNetwork"]
        TargetCritic1["target_critic_1<br/>CriticNetwork"]
        TargetCritic2["target_critic_2<br/>CriticNetwork"]
    end
    
    subgraph "TD3 Key Features"
        TwinCritics["Twin Critics<br/>Clipped Double Q-Learning"]
        DelayedUpdates["Delayed Actor Updates<br/>update_actor_interval=2"]
        TargetSmoothing["Target Policy Smoothing<br/>Noise on target actions"]
    end
    
    Actor --> TwinCritics
    Critic1 --> TwinCritics
    Critic2 --> TwinCritics
    Actor --> DelayedUpdates
    TargetActor --> TargetSmoothing
```

#### Hyperparameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `alpha` | 0.001 | Actor learning rate |
| `beta` | 0.002 | Critic learning rate |
| `gamma` | 0.99 | Discount factor |
| `tau` | 0.05 | Target network soft update factor |
| `max_size` | 10^6 | Replay buffer maximum size |
| `noise_factor` | 0.1 | Exploration noise standard deviation |
| `batch_size` | 256 | Training batch size |

#### Constructor Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `env` | gym.Env | - | Gymnasium environment |
| `input_dims` | int | - | State space dimensionality |
| `update_actor_interval` | int | 2 | Actor update frequency |
| `warmup` | int | 500 | Random action steps before policy |

#### Key Methods

- `choose_action(observation)`: Action selection with exploration
  - **Parameters:** `observation` (np.ndarray) - Current state
  - **Returns:** `mu_star` (tf.Tensor) - Clipped action with noise
  - **Implementation:** [agents/td3.py:55-82]()

- `remember(state, action, reward, new_state, done)`: Store experience
  - **Parameters:** Experience tuple components
  - **Implementation:** [agents/td3.py:84-88]()

- `learn()`: Main TD3 learning algorithm
  - **Implementation:** Twin critic updates, delayed actor updates, target smoothing
  - **Location:** [agents/td3.py:90-156]()

- `update_parameters(tau=None)`: Soft update of target networks
  - **Parameters:** `tau` (float, optional) - Update factor
  - **Implementation:** [agents/td3.py:157-181]()

**Sources:** [agents/td3.py:1-236]()

### DDPGAgent

The `DDPGAgent` class implements the Deep Deterministic Policy Gradient algorithm with simpler architecture than TD3:

```mermaid
graph TB
    subgraph "DDPGAgent Networks"
        Actor["actor<br/>ActorNetwork"]
        Critic["critic<br/>CriticNetwork"]
        TargetActor["target_actor<br/>ActorNetwork"]
        TargetCritic["target_critic<br/>CriticNetwork"]
    end
    
    subgraph "DDPG Features"
        SingleCritic["Single Critic Network"]
        ContinuousUpdates["Continuous Actor Updates"]
        BasicNoise["Basic Gaussian Noise"]
    end
    
    Actor --> SingleCritic
    Critic --> SingleCritic
    Actor --> ContinuousUpdates
    Actor --> BasicNoise
```

#### Hyperparameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `alpha` | 0.001 | Actor learning rate |
| `beta` | 0.002 | Critic learning rate |
| `gamma` | 0.99 | Discount factor |
| `tau` | 0.005 | Target network soft update factor (smaller than TD3) |
| `max_size` | 10^6 | Replay buffer maximum size |
| `noise_factor` | 0.1 | Exploration noise standard deviation |
| `batch_size` | 64 | Training batch size (smaller than TD3) |

#### Key Methods

- `choose_action(state, evaluate=False)`: Action selection
  - **Parameters:** `state` (np.ndarray), `evaluate` (bool) - Disable noise for evaluation
  - **Returns:** Action with optional exploration noise
  - **Implementation:** [agents/ddpg.py:51-57]()

- `learn()`: Main DDPG learning algorithm
  - **Implementation:** Single critic update, actor update each step
  - **Location:** [agents/ddpg.py:63-101]()

**Sources:** [agents/ddpg.py:1-144]()

## Support Components

### ReplayBuffer

The `ReplayBuffer` class implements experience replay for off-policy learning:

```mermaid
graph TB
    subgraph "ReplayBuffer Structure"
        States["states<br/>np.zeros((max_size, input_shape))"]
        Actions["actions<br/>np.zeros((max_size, n_actions))"]
        Rewards["rewards<br/>np.zeros(max_size)"]
        NewStates["new_states<br/>np.zeros((max_size, input_shape))"]
        Terminal["terminal_state<br/>np.zeros(max_size)"]
        Counter["counter<br/>Current position"]
    end
    
    subgraph "Operations"
        Store["store_transition()"]
        Sample["sample(batch_size)"]
    end
    
    Store --> States
    Store --> Actions
    Store --> Rewards
    Store --> NewStates
    Store --> Terminal
    Store --> Counter
    
    Sample --> States
    Sample --> Actions
    Sample --> Rewards
    Sample --> NewStates
    Sample --> Terminal
```

#### Constructor Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `max_size` | int | Maximum buffer capacity |
| `input_shape` | int | State dimensionality |
| `n_actions` | int | Action dimensionality |

#### Methods

- `store_transition(state, action, reward, new_state, done)`: Store experience
  - **Implementation:** Circular buffer with modulo indexing
  - **Location:** [replay_memory/ReplayBuffer.py:13-22]()

- `sample(batch_size)`: Sample random batch
  - **Returns:** Tuple of (states, actions, rewards, new_states, dones)
  - **Implementation:** [replay_memory/ReplayBuffer.py:24-34]()

**Sources:** [replay_memory/ReplayBuffer.py:1-34]()

### Hindsight Experience Replay

The `her_augmentation` function implements HER to enhance learning in sparse reward environments:

```mermaid
graph TB
    subgraph "HER Process"
        Trajectory["Episode Trajectory<br/>obs_array, actions, new_obs_array"]
        FutureSampling["Sample k=4 future goals<br/>for each step"]
        GoalRelabeling["Relabel experiences<br/>desired_goal = achieved_goal"]
        RewardComputation["Compute new rewards<br/>env.compute_reward()"]
        BufferAugmentation["Store augmented experiences<br/>agent.remember()"]
    end
    
    Trajectory --> FutureSampling
    FutureSampling --> GoalRelabeling
    GoalRelabeling --> RewardComputation
    RewardComputation --> BufferAugmentation
```

#### Function Signature

```python
def her_augmentation(agent, obs_array, actions, new_obs_array):
```

#### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `agent` | Agent | TD3Agent or DDPGAgent instance |
| `obs_array` | list | Episode observations |
| `actions` | list | Episode actions |
| `new_obs_array` | list | Episode next observations |

#### Implementation Details

- **k-value**: 4 future goals sampled per step
- **Goal relabeling**: Sets `desired_goal = achieved_goal` from future states
- **Reward computation**: Uses environment's `compute_reward()` method
- **Experience storage**: Automatically stores augmented experiences as terminal (done=True)

**Sources:** [utils/HER.py:1-25]()

## Training Pipeline

### State Processing

Both training scripts process the PandaReach environment's dictionary observations:

```mermaid
graph TB
    subgraph "State Processing Pipeline"
        EnvObs["Environment Observation<br/>{'observation': array, 'achieved_goal': array, 'desired_goal': array}"]
        Extract["Extract Components<br/>curr_obs, curr_achgoal, curr_desgoal"]
        Concatenate["np.concatenate()<br/>Combined state vector"]
        AgentInput["Agent Input<br/>Flattened state"]
    end
    
    EnvObs --> Extract
    Extract --> Concatenate
    Concatenate --> AgentInput
```

#### State Dimensionality

The combined state vector has dimensionality:
```
obs_shape = env.observation_space['observation'].shape[0] + \
            env.observation_space['achieved_goal'].shape[0] + \
            env.observation_space['desired_goal'].shape[0]
```

**Sources:** [training/ddpg_her.py:16-19](), [training/td3_her_training.py:16-19]()

### Training Loop Structure

```mermaid
graph TB
    subgraph "Training Loop Flow"
        EpisodeStart["Episode Start<br/>env.reset()"]
        StepLoop["Step Loop<br/>while not (done or truncated)"]
        ActionSelect["agent.choose_action(state)"]
        EnvStep["env.step(action)"]
        StoreExperience["agent.remember()"]
        StoreTrajectory["Store for HER<br/>obs_array, actions_array"]
        HERProcess["her_augmentation()"]
        OptimizationSteps["Multiple agent.learn()<br/>opt_steps=64"]
        Metrics["Score tracking<br/>Performance monitoring"]
    end
    
    EpisodeStart --> StepLoop
    StepLoop --> ActionSelect
    ActionSelect --> EnvStep
    EnvStep --> StoreExperience
    StoreExperience --> StoreTrajectory
    StepLoop --> HERProcess
    HERProcess --> OptimizationSteps
    OptimizationSteps --> Metrics
```

#### Training Configuration

| Parameter | DDPG | TD3 | Description |
|-----------|------|-----|-------------|
| `n_games` | 1500 | 1500 | Total training episodes |
| `opt_steps` | 64 | 64 | Optimization steps per episode |
| Batch size | 64 | 256 | Training batch size |
| Buffer size | 10^6 | 10^6 | Replay buffer capacity |

**Sources:** [training/ddpg_her.py:8-73](), [training/td3_her_training.py:8-72]()

## Model Persistence

### Checkpoint Management

Both agents support model saving and loading through consistent interfaces:

```mermaid
graph TB
    subgraph "Model Persistence"
        SaveModels["save_models()"]
        LoadModels["load_models()"]
        CheckpointDir["checkpoints_dir<br/>Default: 'ckp/'"]
        ModelPaths["Network-specific paths<br/>actor.h5, critic.h5, etc."]
    end
    
    SaveModels --> CheckpointDir
    LoadModels --> CheckpointDir
    CheckpointDir --> ModelPaths
```

#### File Structure

- **DDPG**: `ckp/ddpg/` directory containing `actor.h5`, `critic.h5`, `target_actor.h5`, `target_critic.h5`
- **TD3**: `ckp/TD3/` directory containing `actor.h5`, `critic_1.h5`, `critic_2.h5`, `target_actor.h5`, `target_critic_1.h5`, `target_critic_2.h5`

**Sources:** [agents/ddpg.py:120-132](), [agents/td3.py:183-199]()

## Performance Monitoring

### Metrics Collection

The training scripts track performance through rolling averages:

```python
score_history.append(score)
avg_score = np.mean(score_history[-100:])
avg_score_history.append(avg_score)
```

#### Key Metrics

- **Episode Score**: Cumulative reward per episode
- **Average Score**: Rolling 100-episode average
- **Step Count**: Steps per episode
- **Best Score**: Highest average score achieved

**Sources:** [training/ddpg_her.py:64-72](), [training/td3_her_training.py:64-71]()