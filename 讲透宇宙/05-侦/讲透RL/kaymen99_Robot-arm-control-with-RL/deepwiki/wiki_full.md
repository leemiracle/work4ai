# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive overview of the robot arm control system that uses reinforcement learning to control a 7 DOF robot arm in the PandaReach-v3 environment. The system implements two continuous control algorithms (DDPG and TD3) enhanced with Hindsight Experience Replay (HER) for improved learning in sparse reward environments.

For detailed implementation information about specific algorithms, see [TD3 Agent](#4.1) and [DDPG Agent](#4.2). For training procedures, see [Training](#6). For evaluation and demonstration, see [Evaluation and Demo](#7).

## System Architecture

The system follows a modular architecture with distinct components for agent implementations, neural networks, memory management, and training orchestration:

```mermaid
graph TB
    subgraph "Entry Points"
        ddpg_her["training/ddpg_her.py"]
        td3_her["training/td3_her_training.py"] 
        main_demo["main.py"]
    end
    
    subgraph "Agent Implementations"
        DDPGAgent["agents/ddpg.py::DDPGAgent"]
        TD3Agent["agents/td3.py::TD3Agent"]
    end
    
    subgraph "Neural Networks"
        ActorNetwork["utils/networks.py::ActorNetwork"]
        CriticNetwork["utils/networks.py::CriticNetwork"]
    end
    
    subgraph "Memory & Learning Enhancement"
        ReplayBuffer["replay_memory/ReplayBuffer.py::ReplayBuffer"]
        HER["utils/HER.py::HER"]
    end
    
    subgraph "Environment"
        PandaReach["panda_gym::PandaReach-v3"]
    end
    
    ddpg_her --> DDPGAgent
    td3_her --> TD3Agent
    main_demo --> DDPGAgent
    main_demo --> TD3Agent
    
    DDPGAgent --> ActorNetwork
    DDPGAgent --> CriticNetwork
    TD3Agent --> ActorNetwork
    TD3Agent --> CriticNetwork
    
    DDPGAgent --> ReplayBuffer
    TD3Agent --> ReplayBuffer
    
    ddpg_her --> HER
    td3_her --> HER
    HER --> ReplayBuffer
    
    ddpg_her --> PandaReach
    td3_her --> PandaReach
    main_demo --> PandaReach
```

Sources: [README.md:1-71](), [training/ddpg_her.py](), [training/td3_her_training.py](), [main.py](), [agents/ddpg.py](), [agents/td3.py](), [utils/networks.py](), [replay_memory/ReplayBuffer.py](), [utils/HER.py]()

## Key Algorithms and Components

The system implements two state-of-the-art continuous control algorithms, each with distinct characteristics:

| Algorithm | Implementation | Key Features | Network Architecture |
|-----------|---------------|--------------|---------------------|
| DDPG | `agents/ddpg.py::DDPGAgent` | Actor-critic with single critic | Actor + Critic + Target networks |
| TD3 | `agents/td3.py::TD3Agent` | Twin critics, delayed updates, target policy smoothing | Actor + Twin Critics + Target networks |

Both algorithms are enhanced with:
- **Hindsight Experience Replay (HER)**: Implemented in `utils/HER.py::HER` to address sparse reward challenges
- **Experience Replay**: Managed by `replay_memory/ReplayBuffer.py::ReplayBuffer` for off-policy learning
- **Neural Networks**: Shared `ActorNetwork` and `CriticNetwork` implementations in `utils/networks.py`

Sources: [README.md:13-23](), [README.md:25-35]()

## Training Pipeline

The training process follows a structured pipeline that integrates environment interaction, experience collection, HER augmentation, and agent learning:

```mermaid
flowchart TD
    EnvInit["PandaReach-v3 Environment\nInitialization"]
    AgentInit["Agent Initialization\n(DDPGAgent or TD3Agent)"]
    NetworkSetup["ActorNetwork & CriticNetwork\nSetup"]
    
    TrainingLoop["Training Loop\n(n_games episodes)"]
    
    EpisodeStart["Episode Start"]
    StateObs["State Observation\n(observation + achieved_goal + desired_goal)"]
    ActionSelect["Agent Action Selection\nwith Exploration Noise"]
    EnvStep["Environment Step\nenv.step(action)"]
    
    ExperienceStore["Store Experience\nReplayBuffer.push()"]
    TrajectoryStore["Store Trajectory\nfor HER Processing"]
    
    EpisodeCheck{"Episode\nComplete?"}
    
    HERProcessing["HER.sample_transitions()\nGoal Relabeling"]
    AgentLearn["Agent Learning\nlearn() method"]
    
    EpisodeStart --> StateObs
    StateObs --> ActionSelect
    ActionSelect --> EnvStep
    EnvStep --> ExperienceStore
    ExperienceStore --> TrajectoryStore
    TrajectoryStore --> EpisodeCheck
    
    EpisodeCheck -->|"No"| StateObs
    EpisodeCheck -->|"Yes"| HERProcessing
    HERProcessing --> AgentLearn
    AgentLearn --> TrainingLoop
    
    EnvInit --> AgentInit
    AgentInit --> NetworkSetup
    NetworkSetup --> TrainingLoop
    TrainingLoop --> EpisodeStart
```

Sources: [README.md:37-44](), [training/ddpg_her.py](), [training/td3_her_training.py]()

## Environment and Problem Domain

The system operates in the PandaReach-v3 environment, which simulates a 7 DOF (Degrees of Freedom) robot arm performing reaching tasks. The environment provides:

- **Observation Space**: Dictionary containing `observation`, `achieved_goal`, and `desired_goal`
- **Action Space**: Continuous actions for joint control
- **Reward Structure**: Sparse binary rewards (successful reach vs. failure)
- **Goal-Conditioned Setup**: Suitable for HER enhancement

The sparse reward nature of the environment makes it particularly challenging for traditional RL algorithms, which is why HER is essential for effective learning.

Sources: [README.md:5-6](), [README.md:27-33]()

## System Entry Points

The system provides three main entry points for different use cases:

1. **DDPG Training**: `training/ddpg_her.py` - Trains the DDPG agent with HER enhancement
2. **TD3 Training**: `training/td3_her_training.py` - Trains the TD3 agent with HER enhancement  
3. **Demo/Evaluation**: `main.py` - Loads and evaluates pre-trained models

Each entry point handles environment setup, agent initialization, and the complete training or evaluation pipeline.

Sources: [README.md:39-42]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)
- [training/ddpg_her.py](training/ddpg_her.py)
- [training/td3_her_training.py](training/td3_her_training.py)

</details>



This document provides quick start instructions for training and running the robot arm control system. It covers environment setup, basic usage patterns, and initial configuration steps needed to begin training reinforcement learning agents.

For detailed information about the neural network architectures, see [Neural Networks](#3). For comprehensive training guides, see [Training](#6). For evaluation and demonstration procedures, see [Evaluation and Demo](#7).

## Prerequisites and Environment Setup

The system requires Python with several key dependencies for reinforcement learning and robotics simulation:

| Component | Purpose |
|-----------|---------|
| `gymnasium` | RL environment interface |
| `panda_gym` | Robot arm simulation environment |
| `tensorflow` | Deep learning framework |
| `numpy` | Numerical computing |

The system is designed to work with the `PandaReach-v3` environment, which provides a 7 DOF robot arm reaching task with continuous action spaces.

Sources: [README.md:1-71](), [training/ddpg_her.py:1-6](), [training/td3_her_training.py:1-6]()

## Quick Start Workflow

The following diagram shows the basic workflow for getting started with the system:

```mermaid
flowchart TD
    A["`**Start**`"] --> B["`**Setup Environment**
    - Install dependencies
    - Clone repository`"]
    
    B --> C["`**Choose Algorithm**
    DDPG or TD3`"]
    
    C --> D["`**Run Training Script**
    python training/ddpg_her.py
    or
    python training/td3_her_training.py`"]
    
    D --> E["`**Monitor Progress**
    - Episode scores
    - Average performance`"]
    
    E --> F["`**Evaluate Model**
    python main.py`"]
    
    F --> G["`**View Results**
    - Animation output
    - Performance metrics`"]
    
    G --> H["`**End**`"]
```

Sources: [README.md:37-41](), [training/ddpg_her.py:8-73](), [training/td3_her_training.py:7-72](), [main.py:1-46]()

## Training Your First Model

### DDPG Training

To train a DDPG agent with Hindsight Experience Replay:

```bash
python training/ddpg_her.py
```

The training script implements a standard RL training loop with HER augmentation:

```mermaid
flowchart TD
    A["`**Start Training**
    training/ddpg_her.py`"] --> B["`**Initialize Environment**
    env = gym.make('PandaReach-v3')`"]
    
    B --> C["`**Create Agent**
    agent = DDPGAgent(env=env, input_dims=obs_shape)`"]
    
    C --> D["`**Episode Loop**
    for i in range(n_games):`"]
    
    D --> E["`**Collect Experience**
    - agent.choose_action(state, False)
    - env.step(action)
    - agent.remember(state, action, reward, new_state, done)`"]
    
    E --> F["`**HER Augmentation**
    her_augmentation(agent, obs_array, actions_array, new_obs_array)`"]
    
    F --> G["`**Learning Phase**
    for _ in range(opt_steps):
        agent.learn()`"]
    
    G --> H["`**Update Metrics**
    - score_history.append(score)
    - avg_score = np.mean(score_history[-100:])`"]
    
    H --> I{"`**More Episodes?**`"}
    I -->|Yes| D
    I -->|No| J["`**Training Complete**`"]
```

Key training parameters are configured directly in the script:
- `n_games = 1500`: Number of training episodes
- `opt_steps = 64`: Optimization steps per episode

Sources: [training/ddpg_her.py:8-73]()

### TD3 Training

To train a TD3 agent with Hindsight Experience Replay:

```bash
python training/td3_her_training.py
```

The TD3 training script follows the same structure as DDPG training but uses the `TD3Agent` class:

| Training Parameter | DDPG Script | TD3 Script |
|-------------------|-------------|------------|
| Agent Class | `DDPGAgent` | `TD3Agent` |
| Environment | `PandaReach-v3` | `PandaReach-v3` |
| Episodes | 1500 | 1500 |
| Optimization Steps | 64 | 64 |
| HER Integration | ✓ | ✓ |

Sources: [training/td3_her_training.py:7-72]()

## State Space Configuration

Both training scripts handle the complex observation space structure of the `PandaReach-v3` environment:

```mermaid
graph LR
    A["`**Environment Observation**
    env.observation_space`"] --> B["`**observation**
    Robot joint states`"]
    
    A --> C["`**achieved_goal**
    Current end-effector position`"]
    
    A --> D["`**desired_goal**
    Target position`"]
    
    B --> E["`**State Concatenation**
    np.concatenate((curr_obs, curr_achgoal, curr_desgoal))`"]
    C --> E
    D --> E
    
    E --> F["`**Agent Input**
    input_dims=obs_shape`"]
```

The state space calculation is performed as:
```python
obs_shape = env.observation_space['observation'].shape[0] + \
            env.observation_space['achieved_goal'].shape[0] + \
            env.observation_space['desired_goal'].shape[0]
```

Sources: [training/ddpg_her.py:17-19](), [training/td3_her_training.py:16-18](), [main.py:8-10]()

## Running Demos and Evaluation

After training, you can evaluate your trained model and create visualizations:

```bash
python main.py
```

The demo script loads a pre-trained agent and creates an animated visualization:

```mermaid
flowchart TD
    A["`**Start Demo**
    python main.py`"] --> B["`**Setup Environment**
    env = gym.make('PandaReach-v3', render_mode='rgb_array')`"]
    
    B --> C["`**Load Trained Agent**
    agent = DDPGAgent(env=env, input_dims=obs_shape)
    agent.load_models()`"]
    
    C --> D["`**Episode Loop**
    for i in range(200):`"]
    
    D --> E["`**Generate Actions**
    action = agent.choose_action(state)`"]
    
    E --> F["`**Execute & Render**
    env.step(action)
    images.append(env.render())`"]
    
    F --> G["`**Save Animation**
    write_apng('anim.png', images, delay=60)`"]
    
    G --> H["`**Display Results**
    Image(filename='anim.png')`"]
```

The demo script generates an animated PNG showing the robot arm's movements during task execution.

Sources: [main.py:1-46]()

## Configuration Basics

### Hyperparameter Modification

Algorithm hyperparameters can be modified by editing the respective agent classes:

| Parameter Type | Location | Examples |
|----------------|----------|----------|
| Learning Rates | `agents/ddpg.py`, `agents/td3.py` | `alpha`, `beta` |
| Discount Factor | Agent classes | `gamma` |
| Network Architecture | `utils/networks.py` | Hidden layers, activation functions |
| Training Parameters | Training scripts | `n_games`, `opt_steps` |

### Environment Configuration

The system uses the `PandaReach-v3` environment with the following characteristics:
- 7 DOF robot arm
- Continuous action space
- Goal-conditioned rewards
- Sparse reward structure (addressed by HER)

Sources: [README.md:43-44]()

## File Structure Overview

```mermaid
graph TD
    A["`**Repository Root**`"] --> B["`**training/**
    Training entry points`"]
    
    A --> C["`**agents/**
    RL algorithm implementations`"]
    
    A --> D["`**utils/**
    Supporting utilities`"]
    
    A --> E["`**replay_memory/**
    Experience storage`"]
    
    A --> F["`**main.py**
    Demo/evaluation script`"]
    
    B --> G["`**ddpg_her.py**
    DDPG training script`"]
    
    B --> H["`**td3_her_training.py**
    TD3 training script`"]
    
    C --> I["`**ddpg.py**
    DDPGAgent class`"]
    
    C --> J["`**td3.py**
    TD3Agent class`"]
    
    D --> K["`**networks.py**
    Neural network architectures`"]
    
    D --> L["`**HER.py**
    Hindsight Experience Replay`"]
```

Sources: [README.md:39-44](), [training/ddpg_her.py:1-6](), [training/td3_her_training.py:1-6](), [main.py:1-6]()

## Next Steps

After completing the quick start process:

1. **Analyze Results**: Monitor training progress through episode scores and average performance metrics
2. **Tune Parameters**: Modify hyperparameters in agent classes for improved performance
3. **Customize Networks**: Adjust neural network architectures in `utils/networks.py`
4. **Advanced Training**: Explore detailed training configurations in [Training](#6)
5. **Algorithm Comparison**: Compare DDPG and TD3 performance characteristics

For detailed implementation information, see [RL Agents](#4). For comprehensive training guides, see [DDPG Training](#6.1) and [TD3 Training](#6.2).

Sources: [README.md:1-71](), [training/ddpg_her.py:8-73](), [training/td3_her_training.py:7-72](), [main.py:1-46]()

---

# Page: Neural Networks

# Neural Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [utils/networks.py](utils/networks.py)

</details>



This document provides detailed documentation of the neural network architectures used in the robot arm control system. The neural networks form the core function approximation components for both the DDPG and TD3 reinforcement learning agents.

For information about how these networks are used within the RL agents, see [RL Agents](#4). For training procedures that utilize these networks, see [Training](#6).

## Purpose and Architecture Overview

The system implements two primary neural network classes that serve as function approximators in the actor-critic reinforcement learning framework:

- **ActorNetwork**: Approximates the policy function π(s) that maps states to continuous actions
- **CriticNetwork**: Approximates the Q-function Q(s,a) that estimates the value of state-action pairs

Both networks are implemented using TensorFlow/Keras and follow a deep feedforward architecture with multiple fully connected layers.

```mermaid
graph TB
    subgraph "ActorNetwork"
        A_Input["State Input<br/>(observation + goals)"]
        A_FC1["Dense Layer 1<br/>512 units, ReLU"]
        A_FC2["Dense Layer 2<br/>256 units, ReLU"]
        A_FC3["Dense Layer 3<br/>256 units, ReLU"]
        A_Output["Output Layer<br/>n_actions units, tanh"]
        
        A_Input --> A_FC1
        A_FC1 --> A_FC2
        A_FC2 --> A_FC3
        A_FC3 --> A_Output
    end
    
    subgraph "CriticNetwork"
        C_StateInput["State Input"]
        C_ActionInput["Action Input"]
        C_Concat["Concatenate<br/>State + Action"]
        C_FC1["Dense Layer 1<br/>512 units, ReLU"]
        C_FC2["Dense Layer 2<br/>256 units, ReLU"]
        C_FC3["Dense Layer 3<br/>256 units, ReLU"]
        C_Output["Output Layer<br/>1 unit, linear"]
        
        C_StateInput --> C_Concat
        C_ActionInput --> C_Concat
        C_Concat --> C_FC1
        C_FC1 --> C_FC2
        C_FC2 --> C_FC3
        C_FC3 --> C_Output
    end
```

**Sources:** [utils/networks.py:6-46]()

## ActorNetwork Implementation

The `ActorNetwork` class implements the policy network that learns to map states to continuous actions for robot arm control.

### Architecture Details

| Layer | Units | Activation | Purpose |
|-------|-------|------------|---------|
| Input | Variable | - | State representation (observation + goals) |
| Dense 1 | 512 | ReLU | Feature extraction |
| Dense 2 | 256 | ReLU | Feature refinement |
| Dense 3 | 256 | ReLU | Action preparation |
| Output | n_actions | tanh | Continuous action output |

### Key Implementation Features

- **Continuous Action Output**: Uses `tanh` activation to bound actions to [-1, 1] range
- **TensorFlow Function Decoration**: The `call` method is decorated with `@tf.function` for performance optimization
- **Checkpoint Management**: Automatically creates checkpoint directories and manages model saving paths
- **Configurable Action Space**: The number of output neurons (`n_actions`) adapts to the environment's action space

```mermaid
graph LR
    subgraph "ActorNetwork Forward Pass"
        State["state"] --> Layer1["self.layer1(state)"]
        Layer1 --> Layer2["self.layer2(action)"]
        Layer2 --> Layer3["self.layer3(action)"]
        Layer3 --> Pi["self.pi(action)"]
        Pi --> Output["Continuous Actions<br/>Range: [-1, 1]"]
    end
```

**Sources:** [utils/networks.py:6-25]()

## CriticNetwork Implementation

The `CriticNetwork` class implements the value function network that estimates Q-values for state-action pairs.

### Architecture Details

| Layer | Units | Activation | Purpose |
|-------|-------|------------|---------|
| Input | Variable | - | Concatenated state and action |
| Dense 1 | 512 | ReLU | State-action feature extraction |
| Dense 2 | 256 | ReLU | Value function approximation |
| Dense 3 | 256 | ReLU | Q-value refinement |
| Output | 1 | None (linear) | Q-value estimation |

### Key Implementation Features

- **State-Action Concatenation**: Combines state and action inputs using `tf.concat([state, action], axis=1)`
- **Linear Output**: No activation function on the output layer allows unrestricted Q-value estimation
- **Single Q-value Output**: Returns a scalar Q-value for the given state-action pair
- **Shared Architecture**: Used by both DDPG and TD3 agents (TD3 uses twin critics)

```mermaid
graph LR
    subgraph "CriticNetwork Forward Pass"
        StateInput["state"] --> Concat["tf.concat([state, action], axis=1)"]
        ActionInput["action"] --> Concat
        Concat --> Layer1["self.layer1(concat)"]
        Layer1 --> Layer2["self.layer2(value)"]
        Layer2 --> Layer3["self.layer3(value)"]
        Layer3 --> Q["self.q(value)"]
        Q --> Output["Q-value<br/>(scalar)"]
    end
```

**Sources:** [utils/networks.py:27-46]()

## Integration with RL Agents

The neural networks integrate seamlessly with both DDPG and TD3 agents through a consistent interface:

```mermaid
graph TB
    subgraph "DDPG Agent Usage"
        DDPG_Actor["ActorNetwork<br/>Policy Network"]
        DDPG_Critic["CriticNetwork<br/>Value Network"]
        DDPG_TargetActor["ActorNetwork<br/>Target Policy"]
        DDPG_TargetCritic["CriticNetwork<br/>Target Value"]
    end
    
    subgraph "TD3 Agent Usage"
        TD3_Actor["ActorNetwork<br/>Policy Network"]
        TD3_Critic1["CriticNetwork<br/>Critic 1"]
        TD3_Critic2["CriticNetwork<br/>Critic 2"]
        TD3_TargetActor["ActorNetwork<br/>Target Policy"]
        TD3_TargetCritic1["CriticNetwork<br/>Target Critic 1"]
        TD3_TargetCritic2["CriticNetwork<br/>Target Critic 2"]
    end
    
    subgraph "Network Classes"
        ActorClass["ActorNetwork Class"]
        CriticClass["CriticNetwork Class"]
    end
    
    ActorClass --> DDPG_Actor
    ActorClass --> DDPG_TargetActor
    ActorClass --> TD3_Actor
    ActorClass --> TD3_TargetActor
    
    CriticClass --> DDPG_Critic
    CriticClass --> DDPG_TargetCritic
    CriticClass --> TD3_Critic1
    CriticClass --> TD3_Critic2
    CriticClass --> TD3_TargetCritic1
    CriticClass --> TD3_TargetCritic2
```

**Sources:** [utils/networks.py:6-46](), [README.md:19-22]()

## Model Management and Checkpoints

Both network classes include built-in checkpoint management functionality:

### Checkpoint Directory Structure
- Default checkpoint directory: `ckp/`
- Model-specific subdirectories created automatically
- Checkpoint files saved with `.h5` extension

### Checkpoint File Naming Convention
- Format: `{checkpoints_dir}{model}/{name}.h5`
- Example: `ckp/ddpg/actor.h5`, `ckp/td3/critic1.h5`

The checkpoint system enables:
- **Model Persistence**: Save trained network weights
- **Resume Training**: Load previously trained models
- **Model Deployment**: Export trained networks for evaluation

**Sources:** [utils/networks.py:7-11](), [utils/networks.py:28-32]()

## Technical Implementation Details

### TensorFlow Function Optimization
Both networks use the `@tf.function` decorator on their `call` methods to enable:
- **Graph Compilation**: Converts Python functions to TensorFlow computational graphs
- **Performance Optimization**: Reduces overhead during training and inference
- **Memory Efficiency**: Optimized memory usage during forward passes

### Network Initialization
- **Layer Definitions**: All layers are defined in the `__init__` method
- **Automatic Directory Creation**: Checkpoint directories are created if they don't exist
- **Flexible Configuration**: Networks accept model names and checkpoint paths as parameters

### Data Flow Characteristics
- **Actor Network**: State → Actions (continuous values in [-1, 1])
- **Critic Network**: State + Action → Q-value (unbounded scalar)
- **Batch Processing**: Both networks support batch processing for efficient training

**Sources:** [utils/networks.py:18-19](), [utils/networks.py:39-40]()

---

# Page: RL Agents

# RL Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agents/ddpg.py](agents/ddpg.py)
- [agents/td3.py](agents/td3.py)

</details>



## Purpose and Scope

This document provides an overview of the reinforcement learning agents implemented in the robot arm control system. The system includes two actor-critic algorithms: DDPG (Deep Deterministic Policy Gradient) and TD3 (Twin Delayed Deep Deterministic Policy Gradient). Both agents are designed for continuous control tasks in the PandaReach-v3 environment.

For detailed implementation specifics of each agent, see [TD3 Agent](#4.1) and [DDPG Agent](#4.2). For information about the neural network architectures used by these agents, see [Neural Networks](#3). For supporting components like memory management and experience replay, see [Supporting Components](#5).

## Agent Architecture Overview

The system implements two distinct agent architectures that share common foundations but differ in their approach to value estimation and policy updates.

```mermaid
graph TB
    subgraph "Common Components"
        ActorNetwork["ActorNetwork"]
        CriticNetwork["CriticNetwork"]
        ReplayBuffer["ReplayBuffer"]
        Environment["PandaReach-v3 Environment"]
    end

    subgraph "DDPGAgent Architecture"
        DDPGAgent["DDPGAgent"]
        DDPG_Actor["actor: ActorNetwork"]
        DDPG_Critic["critic: CriticNetwork"]
        DDPG_TargetActor["target_actor: ActorNetwork"]
        DDPG_TargetCritic["target_critic: CriticNetwork"]
        DDPG_Memory["memory: ReplayBuffer"]
        
        DDPGAgent --> DDPG_Actor
        DDPGAgent --> DDPG_Critic
        DDPGAgent --> DDPG_TargetActor
        DDPGAgent --> DDPG_TargetCritic
        DDPGAgent --> DDPG_Memory
    end

    subgraph "TD3Agent Architecture"
        TD3Agent["TD3Agent"]
        TD3_Actor["actor: ActorNetwork"]
        TD3_Critic1["critic_1: CriticNetwork"]
        TD3_Critic2["critic_2: CriticNetwork"]
        TD3_TargetActor["target_actor: ActorNetwork"]
        TD3_TargetCritic1["target_critic_1: CriticNetwork"]
        TD3_TargetCritic2["target_critic_2: CriticNetwork"]
        TD3_Memory["memory: ReplayBuffer"]
        
        TD3Agent --> TD3_Actor
        TD3Agent --> TD3_Critic1
        TD3Agent --> TD3_Critic2
        TD3Agent --> TD3_TargetActor
        TD3Agent --> TD3_TargetCritic1
        TD3Agent --> TD3_TargetCritic2
        TD3Agent --> TD3_Memory
    end

    ActorNetwork -.-> DDPG_Actor
    ActorNetwork -.-> TD3_Actor
    CriticNetwork -.-> DDPG_Critic
    CriticNetwork -.-> TD3_Critic1
    CriticNetwork -.-> TD3_Critic2
    ReplayBuffer -.-> DDPG_Memory
    ReplayBuffer -.-> TD3_Memory
```

**Sources:** [agents/ddpg.py:32-144](), [agents/td3.py:30-236]()

## Comparative Analysis

The two agents implement different approaches to address the challenges of continuous control in reinforcement learning:

| Feature | DDPGAgent | TD3Agent |
|---------|-----------|----------|
| **Critic Networks** | Single critic | Twin critics (`critic_1`, `critic_2`) |
| **Actor Updates** | Every learning step | Delayed updates (`update_actor_interval=2`) |
| **Target Policy** | Standard target actions | Target policy smoothing with noise |
| **Q-value Estimation** | Single Q-value | Minimum of twin Q-values |
| **Warmup Period** | Not implemented | Configurable warmup period |
| **Batch Size** | 64 | 256 |
| **Tau (Soft Update)** | 0.005 | 0.05 |

**Sources:** [agents/ddpg.py:14-29](), [agents/td3.py:8-28]()

## Key Implementation Differences

### TD3 Enhancements

TD3 implements several key improvements over DDPG to address overestimation bias and improve training stability:

```mermaid
graph TB
    subgraph "TD3 Learning Process"
        SampleBatch["Sample batch from memory"]
        TargetActions["Calculate target actions with noise"]
        TwinCritics["Compute Q-values from both critics"]
        MinimumQ["Take minimum Q-value"]
        CriticUpdate["Update both critic networks"]
        DelayedActor["Delayed actor update<br/>(every 2 critic updates)"]
        TargetUpdate["Soft update target networks"]
        
        SampleBatch --> TargetActions
        TargetActions --> TwinCritics
        TwinCritics --> MinimumQ
        MinimumQ --> CriticUpdate
        CriticUpdate --> DelayedActor
        DelayedActor --> TargetUpdate
    end

    subgraph "DDPG Learning Process"
        DDPGSample["Sample batch from memory"]
        DDPGCritic["Update single critic network"]
        DDPGActor["Update actor network"]
        DDPGTarget["Soft update target networks"]
        
        DDPGSample --> DDPGCritic
        DDPGCritic --> DDPGActor
        DDPGActor --> DDPGTarget
    end
```

**Sources:** [agents/td3.py:90-156](), [agents/ddpg.py:63-101]()

### Action Selection Mechanisms

Both agents implement different strategies for action selection during training:

```mermaid
graph TB
    subgraph "DDPGAgent.choose_action"
        DDPGState["Convert state to tensor"]
        DDPGActor["Get action from actor network"]
        DDPGNoise["Add Gaussian noise if not evaluating"]
        DDPGClip["Clip action to valid range"]
        
        DDPGState --> DDPGActor
        DDPGActor --> DDPGNoise
        DDPGNoise --> DDPGClip
    end

    subgraph "TD3Agent.choose_action"
        TD3Warmup{"time_step < warmup?"}
        TD3Random["Generate random action"]
        TD3State["Convert state to tensor"]
        TD3Actor["Get action from actor network"]
        TD3Noise["Add exploration noise"]
        TD3Clip["Clip action to valid range"]
        
        TD3Warmup -->|Yes| TD3Random
        TD3Warmup -->|No| TD3State
        TD3State --> TD3Actor
        TD3Actor --> TD3Noise
        TD3Random --> TD3Noise
        TD3Noise --> TD3Clip
    end
```

**Sources:** [agents/ddpg.py:51-57](), [agents/td3.py:55-82]()

## Common Agent Interface

Both agents implement a consistent interface for integration with the training pipeline:

### Core Methods

| Method | Purpose | Parameters |
|--------|---------|------------|
| `__init__` | Initialize agent with environment | `env`, `input_dims` |
| `choose_action` | Select action for given state | `observation`, `evaluate=False` |
| `remember` | Store experience in replay buffer | `state`, `action`, `reward`, `new_state`, `done` |
| `learn` | Execute learning algorithm | None |
| `save_models` | Save network weights | None |
| `load_models` | Load network weights | None |

### Shared Hyperparameters

Both agents share several common hyperparameters defined at the module level:

```python
# Learning rates
alpha = 0.001  # Actor network learning rate
beta = 0.002   # Critic network learning rate

# Algorithm parameters
gamma = 0.99   # Discount factor
max_size = 10**6  # Replay buffer size
noise_factor = 0.1  # Exploration noise
```

**Sources:** [agents/ddpg.py:6-29](), [agents/td3.py:7-28]()

## Network Integration

Both agents utilize the same neural network architectures but instantiate them differently:

```mermaid
graph TB
    subgraph "Network Initialization"
        InitNetworks["_initialize_networks()"]
        
        subgraph "DDPG Networks"
            DDPGActorNet["ActorNetwork(name='actor', model='ddpg')"]
            DDPGCriticNet["CriticNetwork(name='critic', model='ddpg')"]
            DDPGTargetActorNet["ActorNetwork(name='target_actor', model='ddpg')"]
            DDPGTargetCriticNet["CriticNetwork(name='target_critic', model='ddpg')"]
        end
        
        subgraph "TD3 Networks"
            TD3ActorNet["ActorNetwork(name='actor', model='TD3')"]
            TD3Critic1Net["CriticNetwork(name='critic_1', model='TD3')"]
            TD3Critic2Net["CriticNetwork(name='critic_2', model='TD3')"]
            TD3TargetActorNet["ActorNetwork(name='target_actor', model='TD3')"]
            TD3TargetCritic1Net["CriticNetwork(name='target_critic_1', model='TD3')"]
            TD3TargetCritic2Net["CriticNetwork(name='target_critic_2', model='TD3')"]
        end
    end
    
    InitNetworks --> DDPGActorNet
    InitNetworks --> TD3ActorNet
```

**Sources:** [agents/ddpg.py:134-144](), [agents/td3.py:201-218]()

## Memory Management

Both agents utilize the same `ReplayBuffer` implementation but with different batch sizes and sampling strategies. The memory interface is consistent across both implementations through the `remember` method, which serves as a wrapper for the buffer's `store_transition` method.

**Sources:** [agents/ddpg.py:44, 59-60](), [agents/td3.py:49, 84-88]()

---

# Page: TD3 Agent

# TD3 Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/td3.py](agents/td3.py)
- [replay_memory/ReplayBuffer.py](replay_memory/ReplayBuffer.py)
- [utils/networks.py](utils/networks.py)

</details>



## Purpose and Scope

This document covers the Twin Delayed Deep Deterministic Policy Gradient (TD3) agent implementation, which is one of the two reinforcement learning algorithms provided in this codebase. The TD3Agent is designed to learn continuous control policies for robotic manipulation tasks, specifically the PandaReach environment.

For information about the DDPG agent implementation, see [DDPG Agent](#4.2). For details about the neural network architectures used by both agents, see [Neural Networks](#3). For the training process using TD3, see [TD3 Training](#6.2).

## Architecture Overview

The `TD3Agent` class implements the TD3 algorithm with three key improvements over DDPG: twin critic networks, delayed actor updates, and target policy smoothing. The agent maintains six neural networks and uses a replay buffer for experience storage.

### TD3Agent Network Architecture

```mermaid
graph TB
    subgraph "TD3Agent Class"
        TD3Agent["TD3Agent"]
        
        subgraph "Primary Networks"
            actor["ActorNetwork<br/>self.actor"]
            critic_1["CriticNetwork<br/>self.critic_1"]
            critic_2["CriticNetwork<br/>self.critic_2"]
        end
        
        subgraph "Target Networks"
            target_actor["ActorNetwork<br/>self.target_actor"]
            target_critic_1["CriticNetwork<br/>self.target_critic_1"]
            target_critic_2["CriticNetwork<br/>self.target_critic_2"]
        end
        
        subgraph "Experience Storage"
            memory["ReplayBuffer<br/>self.memory"]
        end
        
        TD3Agent --> actor
        TD3Agent --> critic_1
        TD3Agent --> critic_2
        TD3Agent --> target_actor
        TD3Agent --> target_critic_1
        TD3Agent --> target_critic_2
        TD3Agent --> memory
    end
```

Sources: [agents/td3.py:30-54](), [agents/td3.py:201-218]()

## Key Components

### Hyperparameters

The TD3Agent uses the following hyperparameters defined at the module level:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `alpha` | 0.001 | Actor learning rate |
| `beta` | 0.002 | Critic learning rate |
| `gamma` | 0.99 | Discount factor |
| `tau` | 0.05 | Target network soft update rate |
| `max_size` | 10^6 | Replay buffer maximum size |
| `noise_factor` | 0.1 | Exploration noise factor |
| `batch_size` | 256 | Training batch size |

Sources: [agents/td3.py:8-28]()

### Network Initialization

The agent initializes six networks during construction:

```mermaid
graph LR
    subgraph "Network Initialization Process"
        init["_initialize_networks()"]
        
        subgraph "Actor Networks"
            actor_net["ActorNetwork<br/>n_actions, name='actor'"]
            target_actor_net["ActorNetwork<br/>n_actions, name='target_actor'"]
        end
        
        subgraph "Critic Networks"
            critic1_net["CriticNetwork<br/>name='critic_1'"]
            critic2_net["CriticNetwork<br/>name='critic_2'"]
            target_critic1_net["CriticNetwork<br/>name='target_critic_1'"]
            target_critic2_net["CriticNetwork<br/>name='target_critic_2'"]
        end
        
        init --> actor_net
        init --> target_actor_net
        init --> critic1_net
        init --> critic2_net
        init --> target_critic1_net
        init --> target_critic2_net
    end
```

All networks are compiled with Adam optimizers and appropriate loss functions. The target networks are initially synchronized with their corresponding primary networks using `update_parameters(tau=1)`.

Sources: [agents/td3.py:201-218](), [agents/td3.py:53]()

## Action Selection

The `choose_action` method implements exploration through noise injection:

### Action Selection Process

```mermaid
flowchart TD
    start["choose_action(observation)"]
    warmup_check{"time_step < warmup?"}
    random_action["Generate random action<br/>mu = np.random.normal(scale=noise_factor)"]
    network_action["Get action from actor network<br/>mu = self.actor(state)[0]"]
    add_noise["Add exploration noise<br/>mu_star = mu + np.random.normal(scale=noise_factor)"]
    clip_action["Clip action to valid range<br/>tf.clip_by_value(mu_star, min_action, max_action)"]
    increment["self.time_step += 1"]
    return_action["return mu_star"]
    
    start --> warmup_check
    warmup_check -->|Yes| random_action
    warmup_check -->|No| network_action
    random_action --> add_noise
    network_action --> add_noise
    add_noise --> clip_action
    clip_action --> increment
    increment --> return_action
```

During the warmup period (first 500 steps by default), actions are selected randomly to encourage exploration. After warmup, the actor network generates actions with added Gaussian noise.

Sources: [agents/td3.py:55-82]()

## Learning Algorithm

The `learn` method implements the core TD3 algorithm with twin critic updates and delayed actor updates:

### TD3 Learning Process

```mermaid
flowchart TD
    start["learn()"]
    memory_check{"memory.counter >= batch_size?"}
    sample["Sample batch from memory<br/>states, actions, rewards, new_states, dones"]
    
    subgraph "Critic Updates"
        target_actions["Calculate target actions<br/>target_actions = target_actor(new_states)"]
        add_target_noise["Add target policy smoothing<br/>target_actions += clipped_noise"]
        compute_targets["Compute target values<br/>target = rewards + gamma * min(q1_new, q2_new)"]
        critic_loss["Calculate critic losses<br/>MSE(target, q1), MSE(target, q2)"]
        update_critics["Apply gradients to both critics"]
    end
    
    delay_check{"learn_step_counter % update_actor_interval == 0?"}
    
    subgraph "Actor Update"
        actor_loss["Calculate actor loss<br/>-mean(critic_1(states, actor(states)))"]
        update_actor["Apply gradients to actor"]
    end
    
    soft_update["Update target networks<br/>update_parameters()"]
    
    start --> memory_check
    memory_check -->|No| return1["return"]
    memory_check -->|Yes| sample
    sample --> target_actions
    target_actions --> add_target_noise
    add_target_noise --> compute_targets
    compute_targets --> critic_loss
    critic_loss --> update_critics
    update_critics --> delay_check
    delay_check -->|No| return2["return"]
    delay_check -->|Yes| actor_loss
    actor_loss --> update_actor
    update_actor --> soft_update
    soft_update --> end_process["end"]
```

The algorithm includes three key TD3 innovations:
1. **Twin Critics**: Two critic networks are updated simultaneously, and the minimum Q-value is used for target computation
2. **Delayed Actor Updates**: The actor is updated every `update_actor_interval` steps (default: 2)
3. **Target Policy Smoothing**: Noise is added to target actions to reduce overestimation bias

Sources: [agents/td3.py:90-156]()

## Target Network Updates

The `update_parameters` method implements soft updates for all target networks:

### Target Network Update Process

```mermaid
graph TB
    subgraph "Soft Update Process"
        start["update_parameters(tau=None)"]
        
        subgraph "Update Operations"
            actor_update["_update_target_network<br/>(target_actor, actor, tau)"]
            critic1_update["_update_target_network<br/>(target_critic_1, critic_1, tau)"]
            critic2_update["_update_target_network<br/>(target_critic_2, critic_2, tau)"]
        end
        
        subgraph "Weight Calculation"
            formula["new_weight = tau * old_weight +<br/>(1 - tau) * old_target_weight"]
        end
        
        start --> actor_update
        start --> critic1_update
        start --> critic2_update
        
        actor_update --> formula
        critic1_update --> formula
        critic2_update --> formula
    end
```

The soft update ensures gradual synchronization of target networks with their primary counterparts, providing training stability.

Sources: [agents/td3.py:157-182](), [agents/td3.py:219-235]()

## Model Persistence

The agent provides methods for saving and loading trained models:

### Model Management Interface

| Method | Purpose | Networks Affected |
|--------|---------|------------------|
| `save_models()` | Save all network weights | All 6 networks |
| `load_models()` | Load all network weights | All 6 networks |
| `remember(state, action, reward, new_state, done)` | Store experience | ReplayBuffer |

The checkpoint files are saved in the `ckp/TD3/` directory with descriptive names like `actor.h5`, `critic_1.h5`, etc.

Sources: [agents/td3.py:183-199](), [agents/td3.py:84-88]()

## Integration with Supporting Components

The TD3Agent integrates with several supporting components:

### Component Dependencies

```mermaid
graph TB
    subgraph "TD3Agent Dependencies"
        TD3Agent["TD3Agent"]
        
        subgraph "Neural Networks"
            ActorNetwork["ActorNetwork<br/>utils.networks"]
            CriticNetwork["CriticNetwork<br/>utils.networks"]
        end
        
        subgraph "Memory Management"
            ReplayBuffer["ReplayBuffer<br/>replay_memory.ReplayBuffer"]
        end
        
        subgraph "Environment Interface"
            env["Environment<br/>env.action_space<br/>env.observation_space"]
        end
        
        TD3Agent --> ActorNetwork
        TD3Agent --> CriticNetwork
        TD3Agent --> ReplayBuffer
        TD3Agent --> env
    end
```

- **Neural Networks**: Uses `ActorNetwork` and `CriticNetwork` from [utils/networks.py]()
- **Memory Management**: Uses `ReplayBuffer` from [replay_memory/ReplayBuffer.py]()
- **Environment**: Interfaces with gymnasium environments through standard action/observation spaces

Sources: [agents/td3.py:1-5](), [agents/td3.py:31-49]()

---

# Page: DDPG Agent

# DDPG Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/ddpg.py](agents/ddpg.py)
- [replay_memory/ReplayBuffer.py](replay_memory/ReplayBuffer.py)
- [utils/networks.py](utils/networks.py)

</details>



This document covers the Deep Deterministic Policy Gradient (DDPG) agent implementation used for robot arm control in continuous action spaces. The DDPG agent is an actor-critic reinforcement learning algorithm specifically designed for environments with continuous action spaces, such as the 7-DOF robot arm reaching task.

For information about the Twin Delayed DDPG (TD3) agent, which builds upon DDPG with additional stability improvements, see [TD3 Agent](#4.1). For details about the underlying neural network architectures, see [Neural Networks](#3).

## Architecture Overview

The DDPG agent follows the actor-critic paradigm with four neural networks and uses experience replay for off-policy learning. The implementation is centered around the `DDPGAgent` class, which orchestrates the training process and manages all network interactions.

### DDPG Agent Component Architecture

```mermaid
graph TB
    subgraph "DDPGAgent Class"
        DDPGAgent["DDPGAgent"]
        
        subgraph "Primary Networks"
            Actor["ActorNetwork<br/>('actor')"]
            Critic["CriticNetwork<br/>('critic')"]
        end
        
        subgraph "Target Networks"
            TargetActor["ActorNetwork<br/>('target_actor')"]
            TargetCritic["CriticNetwork<br/>('target_critic')"]
        end
        
        subgraph "Memory Management"
            ReplayBuffer["ReplayBuffer<br/>(max_size=10^6)"]
        end
        
        subgraph "Core Methods"
            ChooseAction["choose_action()"]
            Remember["remember()"]
            Learn["learn()"]
            UpdateParams["update_parameters()"]
        end
    end
    
    DDPGAgent --> Actor
    DDPGAgent --> Critic
    DDPGAgent --> TargetActor
    DDPGAgent --> TargetCritic
    DDPGAgent --> ReplayBuffer
    
    DDPGAgent --> ChooseAction
    DDPGAgent --> Remember
    DDPGAgent --> Learn
    DDPGAgent --> UpdateParams
    
    ChooseAction --> Actor
    Remember --> ReplayBuffer
    Learn --> Actor
    Learn --> Critic
    Learn --> TargetActor
    Learn --> TargetCritic
    Learn --> ReplayBuffer
    UpdateParams --> TargetActor
    UpdateParams --> TargetCritic
```

Sources: [agents/ddpg.py:32-144](), [utils/networks.py:6-46](), [replay_memory/ReplayBuffer.py:3-34]()

## Core Components

### Primary Networks

The DDPG agent uses two primary networks that are actively trained:

- **Actor Network** (`self.actor`): Outputs continuous actions given input states. Uses tanh activation for bounded actions.
- **Critic Network** (`self.critic`): Evaluates state-action pairs by outputting Q-values for policy evaluation.

Both networks are implemented using the `ActorNetwork` and `CriticNetwork` classes from `utils.networks`, with the actor configured for the environment's action space dimensions.

### Target Networks

Target networks provide training stability by serving as slowly-updated copies of the primary networks:

- **Target Actor** (`self.target_actor`): Used to generate target actions for critic training
- **Target Critic** (`self.target_critic`): Used to compute target Q-values for TD learning

Target networks are updated using soft updates with parameter `tau = 0.005`, implementing the update rule: `θ_target = tau * θ_primary + (1 - tau) * θ_target`.

### Experience Replay

The `ReplayBuffer` instance stores transitions `(state, action, reward, next_state, done)` up to a maximum capacity of 1,000,000 experiences. The buffer supports random sampling of batches for off-policy learning.

Sources: [agents/ddpg.py:32-48](), [agents/ddpg.py:134-144](), [replay_memory/ReplayBuffer.py:3-11]()

## Learning Algorithm

### DDPG Learning Process Flow

```mermaid
flowchart TD
    StartLearn["learn()"]
    CheckMemory{"memory.counter >= batch_size?"}
    SampleBatch["Sample batch from ReplayBuffer"]
    
    subgraph "Critic Update"
        ComputeTargetQ["Compute target Q-values:<br/>target_actions = target_actor(new_states)<br/>target_q = rewards + gamma * target_critic(new_states, target_actions)"]
        ComputeCriticLoss["Compute critic loss:<br/>MSE(target_q, critic(states, actions))"]
        UpdateCritic["Apply gradients to critic"]
    end
    
    subgraph "Actor Update"
        ComputeActorLoss["Compute actor loss:<br/>-mean(critic(states, actor(states)))"]
        UpdateActor["Apply gradients to actor"]
    end
    
    SoftUpdate["update_parameters():<br/>Soft update target networks"]
    
    StartLearn --> CheckMemory
    CheckMemory -->|No| ReturnEarly["return"]
    CheckMemory -->|Yes| SampleBatch
    SampleBatch --> ComputeTargetQ
    ComputeTargetQ --> ComputeCriticLoss
    ComputeCriticLoss --> UpdateCritic
    UpdateCritic --> ComputeActorLoss
    ComputeActorLoss --> UpdateActor
    UpdateActor --> SoftUpdate
```

Sources: [agents/ddpg.py:63-101](), [agents/ddpg.py:104-118]()

The `learn()` method implements the core DDPG training algorithm:

1. **Critic Training**: Updates the critic network to minimize TD error between predicted Q-values and target Q-values computed using target networks
2. **Actor Training**: Updates the actor network to maximize expected Q-values from the critic
3. **Target Updates**: Applies soft updates to target networks for training stability

### Action Selection

The `choose_action()` method handles both training and evaluation modes:

```python
def choose_action(self, state, evaluate=False):
    state = tf.convert_to_tensor([state], dtype=tf.float32)
    actions = self.actor(state)
    if not evaluate:
        actions += tf.random.normal(shape=[self.n_actions], mean=0, stddev=self.noise_factor)
    actions = tf.clip_by_value(actions, self.min_action, self.max_action)
    return actions[0]
```

During training (`evaluate=False`), Gaussian noise with standard deviation `noise_factor = 0.1` is added for exploration. Actions are clipped to the environment's action space bounds.

Sources: [agents/ddpg.py:51-57]()

## Hyperparameters

The DDPG agent uses the following key hyperparameters defined at the module level:

| Parameter | Value | Description |
|-----------|--------|-------------|
| `alpha` | 0.001 | Actor learning rate |
| `beta` | 0.002 | Critic learning rate |
| `gamma` | 0.99 | Discount factor for future rewards |
| `tau` | 0.005 | Soft update rate for target networks |
| `max_size` | 1,000,000 | Maximum replay buffer capacity |
| `noise_factor` | 0.1 | Standard deviation of exploration noise |
| `batch_size` | 64 | Training batch size |

Sources: [agents/ddpg.py:6-29]()

## Initialization and Configuration

The `DDPGAgent` is initialized with an environment and input dimensions:

```python
def __init__(self, env, input_dims):
    # Store hyperparameters
    self.gamma = gamma
    self.tau = tau
    self.batch_size = batch_size
    self.noise_factor = noise_factor
    
    # Extract environment properties
    self.env = env
    self.n_actions = env.action_space.shape[0]
    self.max_action = env.action_space.high[0]
    self.min_action = env.action_space.low[0]
    
    # Initialize components
    self.memory = ReplayBuffer(max_size, input_dims, self.n_actions)
    self._initialize_networks(self.n_actions)
    self.update_parameters(tau=1)  # Hard copy for initial sync
```

The initialization process:
1. Extracts action space properties from the environment
2. Creates a `ReplayBuffer` instance with specified capacity
3. Initializes all four networks via `_initialize_networks()`
4. Performs initial hard copy of weights to target networks

Sources: [agents/ddpg.py:33-47]()

## Model Persistence

The agent provides methods for saving and loading trained models:

- `save_models()`: Saves weights of all four networks to checkpoint files
- `load_models()`: Loads weights from checkpoint files for continued training or evaluation

Model checkpoints are stored in the `ckp/ddpg/` directory with separate files for each network component.

Sources: [agents/ddpg.py:120-132]()

---

# Page: Supporting Components

# Supporting Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [replay_memory/ReplayBuffer.py](replay_memory/ReplayBuffer.py)
- [utils/HER.py](utils/HER.py)

</details>



## Purpose and Scope

This document covers the key supporting components that enable the reinforcement learning system to function effectively. These components provide essential infrastructure for experience storage, replay, and augmentation that are utilized by both DDPG and TD3 agents during training.

The supporting components include the replay buffer for experience storage and the Hindsight Experience Replay (HER) system for experience augmentation. For detailed implementation information about specific components, see [Replay Buffer](#5.1) and [Hindsight Experience Replay](#5.2).

## System Architecture Overview

The supporting components form the backbone of the off-policy reinforcement learning system, enabling efficient experience storage and reuse:

```mermaid
graph TB
    subgraph "Training Scripts"
        DDPGTraining["training/ddpg_her.py"]
        TD3Training["training/td3_her_training.py"]
    end
    
    subgraph "RL Agents"
        DDPGAgent["agents/ddpg.py::DDPGAgent"]
        TD3Agent["agents/td3.py::TD3Agent"]
    end
    
    subgraph "Supporting Components"
        ReplayBuffer["replay_memory/ReplayBuffer.py::ReplayBuffer"]
        HERModule["utils/HER.py::her_augmentation"]
    end
    
    subgraph "Environment"
        PandaEnv["panda_gym::PandaReach-v3"]
    end
    
    DDPGTraining --> DDPGAgent
    TD3Training --> TD3Agent
    
    DDPGAgent --> ReplayBuffer
    TD3Agent --> ReplayBuffer
    
    DDPGTraining --> HERModule
    TD3Training --> HERModule
    
    HERModule --> ReplayBuffer
    
    DDPGAgent --> PandaEnv
    TD3Agent --> PandaEnv
    
    HERModule --> PandaEnv
```

**Sources:** [README.md:1-71](), [replay_memory/ReplayBuffer.py:1-34](), [utils/HER.py:1-25]()

## Component Interaction Flow

The supporting components work together to enhance the learning process through experience storage and augmentation:

```mermaid
sequenceDiagram
    participant Agent as "DDPGAgent/TD3Agent"
    participant Env as "PandaReach-v3"
    participant Buffer as "ReplayBuffer"
    participant HER as "her_augmentation"
    participant Training as "Training Script"
    
    Agent->>Env: "step(action)"
    Env-->>Agent: "obs, reward, done, info"
    Agent->>Buffer: "store_transition(state, action, reward, new_state, done)"
    
    Note over Training: "End of episode"
    Training->>HER: "her_augmentation(agent, obs_array, actions, new_obs_array)"
    
    loop "k=4 times per transition"
        HER->>Env: "compute_reward(future_achgoal, future_achgoal, 1.0)"
        Env-->>HER: "reward"
        HER->>Agent: "remember(state, action, reward, next_state, True)"
        Agent->>Buffer: "store_transition(...)"
    end
    
    Note over Agent: "Learning phase"
    Agent->>Buffer: "sample(batch_size)"
    Buffer-->>Agent: "states, actions, rewards, new_states, dones"
```

**Sources:** [replay_memory/ReplayBuffer.py:13-22](), [utils/HER.py:4-25]()

## Core Components

### ReplayBuffer Class

The `ReplayBuffer` class provides efficient storage and sampling of experiences for off-policy learning algorithms.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `ReplayBuffer` | Experience storage and sampling | `store_transition()`, `sample()` |
| Memory Arrays | Efficient numpy-based storage | `states`, `actions`, `rewards`, `new_states`, `terminal_state` |
| Circular Buffer | Fixed-size memory with automatic overwriting | Managed by `counter` and `size` |

The buffer maintains a fixed-size memory that automatically overwrites old experiences when full, ensuring constant memory usage during training.

**Sources:** [replay_memory/ReplayBuffer.py:3-34]()

### HER Augmentation System

The HER system enhances learning in sparse reward environments by relabeling past experiences with different goals.

| Component | Purpose | Parameters |
|-----------|---------|------------|
| `her_augmentation()` | Experience relabeling and augmentation | `agent`, `obs_array`, `actions`, `new_obs_array` |
| Future Goal Sampling | Selects random future states as goals | `k=4` augmentations per transition |
| Reward Computation | Computes rewards for relabeled experiences | Uses `agent.env.compute_reward()` |

The system creates additional learning experiences by treating achieved states from the episode as desired goals, significantly improving sample efficiency in goal-conditioned environments.

**Sources:** [utils/HER.py:4-25]()

## Component Integration

The supporting components integrate seamlessly with the agent-environment interaction loop:

```mermaid
graph LR
    subgraph "Experience Collection"
        EnvStep["env.step()"]
        DirectStore["buffer.store_transition()"]
        TrajStore["Trajectory Arrays"]
    end
    
    subgraph "Experience Augmentation"
        HERFunc["her_augmentation()"]
        GoalRelabel["Goal Relabeling"]
        RewardComp["env.compute_reward()"]
        AugStore["agent.remember()"]
    end
    
    subgraph "Experience Sampling"
        BatchSample["buffer.sample()"]
        AgentLearn["agent.learn()"]
    end
    
    EnvStep --> DirectStore
    EnvStep --> TrajStore
    TrajStore --> HERFunc
    HERFunc --> GoalRelabel
    GoalRelabel --> RewardComp
    RewardComp --> AugStore
    AugStore --> DirectStore
    DirectStore --> BatchSample
    BatchSample --> AgentLearn
```

**Sources:** [replay_memory/ReplayBuffer.py:13-34](), [utils/HER.py:4-25]()

## Technical Specifications

### Memory Management

The replay buffer uses a circular buffer approach with the following characteristics:

- **Fixed Size**: Configurable maximum capacity prevents memory overflow
- **Circular Overwriting**: Old experiences are automatically replaced when capacity is reached
- **Efficient Sampling**: Random batch sampling without replacement for training
- **Numpy Arrays**: Optimized storage using contiguous memory arrays

### HER Parameters

The HER augmentation system uses specific hyperparameters:

- **k=4**: Number of future goals sampled per original transition
- **Future Strategy**: Random sampling from future timesteps in the same episode
- **Reward Computation**: Uses environment's native reward function for consistency
- **State Concatenation**: Combines observation, achieved goal, and desired goal

**Sources:** [replay_memory/ReplayBuffer.py:4-11](), [utils/HER.py:5-6]()

## Performance Considerations

The supporting components are designed for efficient operation during training:

- **Memory Efficiency**: Fixed-size arrays prevent memory growth during long training sessions
- **Sampling Speed**: Numpy-based operations ensure fast batch sampling
- **HER Overhead**: 4x experience augmentation provides significant learning benefits with manageable computational cost
- **Buffer Size**: Configurable to balance memory usage with experience diversity

These components enable stable, efficient training of both DDPG and TD3 agents in the goal-conditioned robotic manipulation environment.

**Sources:** [replay_memory/ReplayBuffer.py:24-34](), [utils/HER.py:9-25]()

---

# Page: Replay Buffer

# Replay Buffer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [replay_memory/ReplayBuffer.py](replay_memory/ReplayBuffer.py)

</details>



## Purpose and Scope

This document covers the implementation and usage of the experience replay buffer system used for off-policy learning in the robot arm control system. The `ReplayBuffer` class provides efficient storage and sampling of experience transitions for both DDPG and TD3 agents.

For information about how experiences are augmented through goal relabeling, see [Hindsight Experience Replay](#5.2). For details about the agents that use this buffer, see [RL Agents](#4).

## Overview

The replay buffer is a core component of off-policy reinforcement learning algorithms. It stores experience transitions `(state, action, reward, next_state, done)` collected during environment interaction and provides random sampling for training neural networks. This mechanism enables:

- **Sample efficiency**: Reusing past experiences multiple times
- **Stability**: Breaking correlation between consecutive experiences
- **Off-policy learning**: Training on experiences collected under different policies

## Architecture

The `ReplayBuffer` class implements a circular buffer with fixed capacity that efficiently manages memory allocation and provides uniform random sampling.

### Memory Structure

```mermaid
graph TB
    subgraph "ReplayBuffer Memory Layout"
        BufferCapacity["max_size: Maximum buffer capacity"]
        Counter["counter: Number of transitions stored"]
        
        subgraph "Experience Arrays"
            States["states: np.array(max_size, input_shape)"]
            Actions["actions: np.array(max_size, n_actions)"]
            Rewards["rewards: np.array(max_size)"]
            NewStates["new_states: np.array(max_size, input_shape)"]
            Terminal["terminal_state: np.array(max_size)"]
        end
        
        subgraph "Operations"
            Store["store_transition()"]
            Sample["sample()"]
        end
    end
    
    BufferCapacity --> States
    BufferCapacity --> Actions
    BufferCapacity --> Rewards
    BufferCapacity --> NewStates
    BufferCapacity --> Terminal
    
    Counter --> Store
    Store --> States
    Store --> Actions
    Store --> Rewards
    Store --> NewStates
    Store --> Terminal
    
    Sample --> States
    Sample --> Actions
    Sample --> Rewards
    Sample --> NewStates
    Sample --> Terminal
```

**Sources**: [replay_memory/ReplayBuffer.py:1-34]()

### Class Structure

| Component | Type | Purpose |
|-----------|------|---------|
| `size` | int | Maximum buffer capacity |
| `counter` | int | Total number of transitions stored |
| `states` | np.array | Current state observations |
| `actions` | np.array | Actions taken |
| `rewards` | np.array | Rewards received |
| `new_states` | np.array | Next state observations |
| `terminal_state` | np.array | Episode termination flags |

**Sources**: [replay_memory/ReplayBuffer.py:4-11]()

## Key Operations

### Experience Storage

The `store_transition` method implements circular buffer storage with automatic index wrapping:

```mermaid
flowchart TD
    StoreCall["store_transition(state, action, reward, new_state, done)"]
    CalcIndex["index = counter % size"]
    StoreData["Store data at index position"]
    Increment["counter += 1"]
    
    StoreCall --> CalcIndex
    CalcIndex --> StoreData
    StoreData --> Increment
    
    subgraph "Circular Buffer Behavior"
        OverwriteOld["When buffer full: overwrites oldest experiences"]
    end
    
    CalcIndex --> OverwriteOld
```

**Sources**: [replay_memory/ReplayBuffer.py:13-22]()

### Batch Sampling

The `sample` method provides uniform random sampling without replacement:

```mermaid
flowchart TD
    SampleCall["sample(batch_size)"]
    CalcMaxMem["max_memory = min(size, counter)"]
    RandomChoice["batch = np.random.choice(max_memory, batch_size, replace=False)"]
    ExtractData["Extract states, actions, rewards, new_states, dones"]
    ReturnBatch["Return batch tuple"]
    
    SampleCall --> CalcMaxMem
    CalcMaxMem --> RandomChoice
    RandomChoice --> ExtractData
    ExtractData --> ReturnBatch
    
    subgraph "Sampling Constraints"
        NoReplace["replace=False: No duplicate experiences in batch"]
        MaxMemory["Only sample from filled portion of buffer"]
    end
    
    RandomChoice --> NoReplace
    CalcMaxMem --> MaxMemory
```

**Sources**: [replay_memory/ReplayBuffer.py:24-34]()

## Integration with RL System

The replay buffer serves as the central experience storage component for both DDPG and TD3 agents:

```mermaid
graph TB
    subgraph "Experience Collection"
        Environment["Environment"]
        Agent["RL Agent (DDPG/TD3)"]
        Experience["Experience Tuple"]
    end
    
    subgraph "Storage System"
        ReplayBuffer["ReplayBuffer"]
        HER["HER Augmentation"]
        
        subgraph "Buffer Operations"
            StoreTransition["store_transition()"]
            SampleBatch["sample()"]
        end
    end
    
    subgraph "Learning Process"
        BatchData["Training Batch"]
        NetworkUpdate["Network Updates"]
    end
    
    Environment --> Agent
    Agent --> Experience
    Experience --> StoreTransition
    Experience --> HER
    HER --> StoreTransition
    StoreTransition --> ReplayBuffer
    
    ReplayBuffer --> SampleBatch
    SampleBatch --> BatchData
    BatchData --> NetworkUpdate
    NetworkUpdate --> Agent
```

**Sources**: [replay_memory/ReplayBuffer.py:1-34]()

## Memory Management

### Buffer Capacity

The circular buffer design provides efficient memory usage:

- **Fixed allocation**: Memory is allocated once during initialization
- **Constant space complexity**: O(max_size) regardless of training duration
- **Automatic overwriting**: Oldest experiences are replaced when buffer is full

### Performance Characteristics

| Operation | Time Complexity | Description |
|-----------|-----------------|-------------|
| Initialization | O(max_size) | Pre-allocates all arrays |
| `store_transition` | O(1) | Constant time insertion |
| `sample` | O(batch_size) | Linear in batch size |

**Sources**: [replay_memory/ReplayBuffer.py:4-11](), [replay_memory/ReplayBuffer.py:13-22](), [replay_memory/ReplayBuffer.py:24-34]()

## Usage Pattern

The replay buffer follows a typical usage pattern in the training loop:

1. **Initialization**: Create buffer with specified capacity and dimensions
2. **Collection phase**: Store experiences during environment interaction
3. **Learning phase**: Sample random batches for network training
4. **Repeat**: Continue collection and learning cycles

The buffer capacity typically ranges from 10,000 to 1,000,000 experiences depending on the complexity of the task and available memory.

**Sources**: [replay_memory/ReplayBuffer.py:1-34]()

---

# Page: Hindsight Experience Replay

# Hindsight Experience Replay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [utils/HER.py](utils/HER.py)

</details>



## Purpose and Scope

This document covers the Hindsight Experience Replay (HER) implementation in the robot arm control system. HER is a technique designed to address the challenge of sparse and binary rewards in reinforcement learning environments, particularly in goal-conditioned tasks where the agent rarely receives positive feedback. The implementation augments the replay buffer with synthetic experiences to accelerate learning in environments with sparse rewards.

For information about the replay buffer that HER augments, see [Replay Buffer](#5.1). For details on how HER is integrated into the training process, see [Training](#6).

## Conceptual Overview

HER addresses the fundamental challenge in goal-conditioned reinforcement learning where agents receive sparse rewards. In traditional RL settings, an agent might only receive a positive reward when it successfully reaches the exact target goal, making learning extremely difficult since successful experiences are rare.

The key insight behind HER is that failed attempts can be reinterpreted as successful attempts toward different goals. By relabeling past experiences with alternative goals that were actually achieved, the agent can learn from every interaction with the environment, dramatically improving sample efficiency.

### HER Algorithm Flow

```mermaid
flowchart TD
    TrajectoryCollection["Trajectory Collection"] --> TrajectoryStorage["Store in obs_array, actions, new_obs_array"]
    TrajectoryStorage --> HERProcess["her_augmentation()"]
    HERProcess --> IterateSteps["Iterate through trajectory steps"]
    IterateSteps --> SampleFuture["Sample k=4 future states"]
    SampleFuture --> ExtractGoal["Extract future_achgoal from future state"]
    ExtractGoal --> CreateSynthetic["Create synthetic experience with future_achgoal as desired goal"]
    CreateSynthetic --> ComputeReward["Compute reward using agent.env.compute_reward()"]
    ComputeReward --> StoreAugmented["Store augmented experience via agent.remember()"]
    StoreAugmented --> MoreFuture{"More future states?"}
    MoreFuture -->|Yes| SampleFuture
    MoreFuture -->|No| MoreSteps{"More trajectory steps?"}
    MoreSteps -->|Yes| IterateSteps
    MoreSteps -->|No| Complete["HER augmentation complete"]
```

Sources: [utils/HER.py:1-25]()

## Implementation Details

### Core Function

The HER implementation consists of a single function `her_augmentation` that processes collected trajectories and generates synthetic experiences.

```python
def her_augmentation(agent, obs_array, actions, new_obs_array):
```

The function takes four parameters:
- `agent`: The RL agent containing the environment and replay buffer
- `obs_array`: Array of observations from the trajectory
- `actions`: Array of actions taken during the trajectory  
- `new_obs_array`: Array of next observations from the trajectory

### HER Processing Algorithm

```mermaid
graph TB
    subgraph "Input Data"
        ObsArray["obs_array<br/>Original observations"]
        Actions["actions<br/>Actions taken"]
        NewObsArray["new_obs_array<br/>Next observations"]
    end
    
    subgraph "HER Parameters"
        K["k = 4<br/>Future goals sampling"]
        Size["size = len(actions)<br/>Trajectory length"]
    end
    
    subgraph "Processing Loop"
        IndexLoop["for index in range(size)"]
        KLoop["for _ in range(k)"]
        FutureSample["future = np.random.randint(index, size)"]
        GoalExtract["Extract future_achgoal from new_obs_array[future]"]
    end
    
    subgraph "Synthetic Experience Creation"
        StateConcat["state = np.concatenate((obs, future_achgoal, future_achgoal))"]
        NextStateConcat["next_state = np.concatenate((new_obs, future_achgoal, future_achgoal))"]
        ActionSelect["action = actions[future]"]
        RewardCompute["reward = agent.env.compute_reward(future_achgoal, future_achgoal, 1.0)"]
    end
    
    subgraph "Buffer Storage"
        Remember["agent.remember(state, action, reward, next_state, True)"]
    end
    
    ObsArray --> IndexLoop
    Actions --> IndexLoop
    NewObsArray --> IndexLoop
    K --> KLoop
    Size --> IndexLoop
    
    IndexLoop --> KLoop
    KLoop --> FutureSample
    FutureSample --> GoalExtract
    GoalExtract --> StateConcat
    GoalExtract --> NextStateConcat
    GoalExtract --> ActionSelect
    GoalExtract --> RewardCompute
    
    StateConcat --> Remember
    NextStateConcat --> Remember
    ActionSelect --> Remember
    RewardCompute --> Remember
```

Sources: [utils/HER.py:4-25]()

### Key Implementation Details

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| **Sampling Strategy** | `k = 4` future goals per trajectory step | Controls augmentation density |
| **Future Selection** | `np.random.randint(index, size)` | Ensures temporal consistency |
| **Goal Relabeling** | `future_achgoal` becomes desired goal | Creates achievable synthetic goals |
| **State Construction** | `np.concatenate((obs, future_achgoal, future_achgoal))` | Formats state for agent |
| **Reward Computation** | `agent.env.compute_reward(future_achgoal, future_achgoal, 1.0)` | Generates reward for synthetic experience |
| **Storage** | `agent.remember(state, action, reward, next_state, True)` | Adds to replay buffer |

The implementation ensures that:
- Only future states are used as goals (maintains temporal consistency)
- The same achieved goal is used as both the achieved and desired goal in synthetic experiences
- The `done` flag is set to `True` for all synthetic experiences since the goal is always achieved

Sources: [utils/HER.py:6-25]()

## Integration with Training System

### System Integration Flow

```mermaid
graph TB
    subgraph "Training Scripts"
        DDPGTraining["ddpg_her.py"]
        TD3Training["td3_her_training.py"]
    end
    
    subgraph "Episode Execution"
        Environment["PandaReach-v3 Environment"]
        Agent["DDPG/TD3 Agent"]
        TrajectoryArrays["obs_array, actions, new_obs_array"]
    end
    
    subgraph "HER Processing"
        HERFunction["her_augmentation()"]
        SyntheticExp["Synthetic Experiences"]
    end
    
    subgraph "Learning"
        ReplayBuffer["ReplayBuffer"]
        AgentLearning["Agent Learning Phase"]
    end
    
    DDPGTraining --> Environment
    TD3Training --> Environment
    Environment --> Agent
    Agent --> TrajectoryArrays
    TrajectoryArrays --> HERFunction
    HERFunction --> SyntheticExp
    SyntheticExp --> ReplayBuffer
    ReplayBuffer --> AgentLearning
    AgentLearning --> Agent
```

Sources: [README.md:25-35](), [utils/HER.py:1-25]()

### Goal-Conditioned Environment Structure

The HER implementation assumes a goal-conditioned environment where observations contain three components:

| Component | Description | Usage in HER |
|-----------|-------------|--------------|
| **observation** | Current state of the environment | Used in synthetic state construction |
| **achieved_goal** | Goal that was actually achieved | Becomes desired goal in synthetic experiences |
| **desired_goal** | Original target goal | Replaced with achieved goal in augmentation |

The observation dictionary structure is processed by extracting values using:
```python
obs, _, _ = obs_array[future].values()
_, future_achgoal, _ = new_obs_array[future].values()
```

Sources: [utils/HER.py:13-19]()

## Benefits and Impact

### Learning Acceleration

HER significantly improves sample efficiency by:
- Converting failed attempts into successful learning experiences
- Ensuring every trajectory contributes meaningful training data
- Reducing the impact of sparse reward signals

### Robustness in Sparse Reward Environments

The technique is particularly effective in:
- Robotic manipulation tasks with precise goal requirements
- Environments where success is rare without prior knowledge
- Goal-conditioned tasks where binary rewards are common

The implementation multiplies the effective size of training data by a factor of `k + 1` (original experience plus `k` synthetic experiences per trajectory step), dramatically improving learning efficiency in sparse reward environments.

Sources: [README.md:25-35](), [utils/HER.py:1-25]()

---

# Page: Training

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [training/ddpg_her.py](training/ddpg_her.py)
- [training/td3_her_training.py](training/td3_her_training.py)

</details>



This document covers the training process for the robot arm control system, including the main training loop, environment setup, and integration with Hindsight Experience Replay (HER). The training system supports both DDPG and TD3 algorithms in the PandaReach-v3 environment.

For detailed information about the specific agent implementations, see [DDPG Agent](#4.2) and [TD3 Agent](#4.1). For information about the HER augmentation process, see [Hindsight Experience Replay](#5.2).

## Overview

The training system implements a standardized approach for training both DDPG and TD3 agents using continuous reinforcement learning in the PandaReach-v3 environment. The system incorporates HER to enhance learning efficiency in sparse reward environments and provides consistent performance tracking across different algorithms.

## Training Architecture

The training system follows a modular architecture where the main training scripts orchestrate the interaction between agents, environment, and enhancement techniques.

```mermaid
graph TB
    subgraph "Training Scripts"
        ddpg_her["ddpg_her.py"]
        td3_her["td3_her_training.py"]
    end
    
    subgraph "Environment Layer"
        env["PandaReach-v3"]
        obs_space["observation_space"]
        action_space["action_space"]
    end
    
    subgraph "Agent Layer"
        ddpg_agent["DDPGAgent"]
        td3_agent["TD3Agent"]
    end
    
    subgraph "Enhancement Layer"
        her_aug["her_augmentation"]
        replay_buffer["ReplayBuffer"]
    end
    
    ddpg_her --> env
    td3_her --> env
    ddpg_her --> ddpg_agent
    td3_her --> td3_agent
    
    env --> obs_space
    env --> action_space
    
    ddpg_agent --> replay_buffer
    td3_agent --> replay_buffer
    
    ddpg_her --> her_aug
    td3_her --> her_aug
    her_aug --> replay_buffer
```

Sources: [training/ddpg_her.py:1-73](), [training/td3_her_training.py:1-72]()

## Training Loop Structure

Both training scripts follow an identical structure with the main differences being the agent type instantiation. The training process consists of episode execution, experience collection, HER augmentation, and agent learning.

```mermaid
flowchart TD
    start["Training Start"] --> env_setup["env = gym.make('PandaReach-v3')"]
    env_setup --> obs_calc["obs_shape = observation + achieved_goal + desired_goal"]
    obs_calc --> agent_init["agent = DDPGAgent/TD3Agent(env, input_dims)"]
    
    agent_init --> episode_loop["Episode Loop (n_games=1500)"]
    episode_loop --> episode_reset["observation, info = env.reset()"]
    episode_reset --> step_loop["Step Loop (while not done/truncated)"]
    
    step_loop --> state_concat["state = np.concatenate((curr_obs, curr_achgoal, curr_desgoal))"]
    state_concat --> choose_action["action = agent.choose_action(state, False)"]
    choose_action --> env_step["new_observation, reward, done, truncated, _ = env.step(action)"]
    env_step --> remember["agent.remember(state, action, reward, new_state, done)"]
    remember --> store_trajectory["Store in obs_array, actions_array, new_obs_array"]
    
    store_trajectory --> step_check{"done or truncated?"}
    step_check -->|No| step_loop
    step_check -->|Yes| her_augment["her_augmentation(agent, obs_array, actions_array, new_obs_array)"]
    
    her_augment --> opt_loop["Optimization Loop (opt_steps=64)"]
    opt_loop --> agent_learn["agent.learn()"]
    agent_learn --> opt_check{"More opt steps?"}
    opt_check -->|Yes| agent_learn
    opt_check -->|No| score_update["Update score_history, avg_score_history"]
    
    score_update --> episode_check{"More episodes?"}
    episode_check -->|Yes| episode_loop
    episode_check -->|No| training_end["Training Complete"]
```

Sources: [training/ddpg_her.py:23-73](), [training/td3_her_training.py:22-72]()

## Environment and State Processing

The training system uses the PandaReach-v3 environment from the panda-gym library. The observation space contains three components that are concatenated to form the agent's state representation.

| Component | Description | Source |
|-----------|-------------|---------|
| `observation` | Robot arm joint positions and velocities | `env.observation_space['observation']` |
| `achieved_goal` | Current end-effector position | `env.observation_space['achieved_goal']` |
| `desired_goal` | Target position for the end-effector | `env.observation_space['desired_goal']` |

The state concatenation process occurs at each step:

```python
# From training scripts
curr_obs, curr_achgoal, curr_desgoal = observation.values()
state = np.concatenate((curr_obs, curr_achgoal, curr_desgoal))
```

Sources: [training/ddpg_her.py:16-19](), [training/ddpg_her.py:36-37](), [training/td3_her_training.py:15-18](), [training/td3_her_training.py:35-36]()

## HER Integration

The training system integrates HER after each episode to augment the replay buffer with additional learning experiences. This integration follows a specific pattern where trajectory data is collected during episode execution and then processed by the `her_augmentation` function.

```mermaid
graph LR
    subgraph "Episode Execution"
        collect_obs["obs_array.append(observation)"]
        collect_actions["actions_array.append(action)"]
        collect_new_obs["new_obs_array.append(new_observation)"]
    end
    
    subgraph "HER Processing"
        her_call["her_augmentation(agent, obs_array, actions_array, new_obs_array)"]
        goal_relabel["Goal Relabeling"]
        buffer_augment["Additional Experiences → ReplayBuffer"]
    end
    
    collect_obs --> her_call
    collect_actions --> her_call
    collect_new_obs --> her_call
    her_call --> goal_relabel
    goal_relabel --> buffer_augment
```

Sources: [training/ddpg_her.py:29-32](), [training/ddpg_her.py:50-52](), [training/ddpg_her.py:58-59](), [training/td3_her_training.py:28-31](), [training/td3_her_training.py:49-51](), [training/td3_her_training.py:57-58]()

## Training Configuration

Both training scripts use identical hyperparameters and configuration settings:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `n_games` | 1500 | Total number of training episodes |
| `opt_steps` | 64 | Number of optimization steps per episode |
| `best_score` | 0 | Tracking variable for best average score |

The training process tracks performance metrics including episode scores, average scores over the last 100 episodes, and best average score achieved during training.

Sources: [training/ddpg_her.py:10-14](), [training/td3_her_training.py:9-13]()

## DDPG vs TD3 Training Comparison

While both training scripts follow the same structure, they differ in the agent initialization and internal learning mechanics:

```mermaid
graph TB
    subgraph "DDPG Training"
        ddpg_import["from agents.ddpg import DDPGAgent"]
        ddpg_init["DDPGAgent(env=env, input_dims=obs_shape)"]
        ddpg_learn["agent.learn() - Single Critic Updates"]
    end
    
    subgraph "TD3 Training"
        td3_import["from agents.td3 import TD3Agent"]
        td3_init["TD3Agent(env=env, input_dims=obs_shape)"]
        td3_learn["agent.learn() - Twin Critic Updates + Delayed Actor"]
    end
    
    subgraph "Shared Components"
        shared_env["PandaReach-v3 Environment"]
        shared_her["her_augmentation"]
        shared_loop["Identical Training Loop Structure"]
    end
    
    ddpg_import --> ddpg_init
    td3_import --> td3_init
    ddpg_init --> shared_env
    td3_init --> shared_env
    ddpg_learn --> shared_her
    td3_learn --> shared_her
    shared_env --> shared_loop
```

Sources: [training/ddpg_her.py:4](), [training/ddpg_her.py:21](), [training/td3_her_training.py:4](), [training/td3_her_training.py:20]()

## Performance Tracking

The training system implements comprehensive performance tracking that monitors learning progress across episodes:

```python
# Performance tracking implementation
score_history.append(score)
avg_score = np.mean(score_history[-100:])
avg_score_history.append(avg_score)

if avg_score > best_score:
    best_score = avg_score

print(f"Episode {i} steps {step} score {score:.1f} avg score {avg_score:.1f}")
```

This tracking system provides:
- Episode-by-episode score recording
- Rolling average over the last 100 episodes
- Best average score tracking
- Real-time progress monitoring during training

Sources: [training/ddpg_her.py:64-72](), [training/td3_her_training.py:63-71]()

---

# Page: DDPG Training

# DDPG Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/ddpg.py](agents/ddpg.py)
- [training/ddpg_her.py](training/ddpg_her.py)
- [utils/HER.py](utils/HER.py)

</details>



This document provides a detailed guide for training the DDPG (Deep Deterministic Policy Gradient) agent with HER (Hindsight Experience Replay) in the PandaReach environment. It covers the complete training pipeline implementation in [training/ddpg_her.py](), including episode execution, experience collection, HER augmentation, and performance tracking.

For information about the DDPG agent implementation details, see [DDPG Agent](#4.2). For HER implementation specifics, see [Hindsight Experience Replay](#5.2). For TD3 training procedures, see [TD3 Training](#6.2).

## Training Configuration

The DDPG training script defines several key hyperparameters that control the training process:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `n_games` | 1500 | Total number of training episodes |
| `opt_steps` | 64 | Number of optimization steps per episode |
| `best_score` | 0 | Tracks best average score achieved |

The training environment is configured using the PandaReach-v3 environment from panda-gym, which provides a 7-DOF robot arm reaching task. The observation space combines three components: `observation`, `achieved_goal`, and `desired_goal`, which are concatenated to form the agent's state representation.

```mermaid
graph TD
    EnvSetup["`gym.make('PandaReach-v3')`"] --> ObsCalc["`obs_shape calculation`"]
    ObsCalc --> StateShape["`observation + achieved_goal + desired_goal`"]
    StateShape --> AgentInit["`DDPGAgent(env, input_dims=obs_shape)`"]
    AgentInit --> TrainingLoop["`for i in range(n_games)`"]
    
    TrainingLoop --> EpisodeVars["`Initialize episode variables`"]
    EpisodeVars --> Arrays["`obs_array, actions_array, new_obs_array`"]
    Arrays --> EnvReset["`env.reset()`"]
```

Sources: [training/ddpg_her.py:16-21]()

## Training Process Flow

The main training loop orchestrates the complete learning process, integrating episode execution, experience collection, HER augmentation, and agent optimization:

```mermaid
flowchart TD
    MainLoop["`for i in range(n_games)`"] --> EpisodeInit["`Initialize episode tracking`"]
    EpisodeInit --> ObsReset["`observation, info = env.reset()`"]
    ObsReset --> EpisodeLoop["`while not (done or truncated)`"]
    
    EpisodeLoop --> StateConcat["`state = np.concatenate((curr_obs, curr_achgoal, curr_desgoal))`"]
    StateConcat --> ActionChoice["`action = agent.choose_action(state, False)`"]
    ActionChoice --> EnvStep["`env.step(np.array(action))`"]
    EnvStep --> StoreExp["`agent.remember(state, action, reward, new_state, done)`"]
    StoreExp --> TrackArrays["`Store in obs_array, actions_array, new_obs_array`"]
    TrackArrays --> EpisodeLoop
    
    EpisodeLoop --> HERCall["`her_augmentation(agent, obs_array, actions_array, new_obs_array)`"]
    HERCall --> OptLoop["`for _ in range(opt_steps): agent.learn()`"]
    OptLoop --> MetricsUpdate["`Update score_history, avg_score_history`"]
    MetricsUpdate --> BestScore["`Update best_score if improved`"]
    BestScore --> MainLoop
```

Sources: [training/ddpg_her.py:23-72]()

## Episode Execution

Each training episode follows a structured execution pattern that collects trajectory data for both direct storage and HER augmentation:

```mermaid
graph TD
    EpisodeStart["`done = False, truncated = False`"] --> ArrayInit["`obs_array = [], actions_array = [], new_obs_array = []`"]
    ArrayInit --> ObsReset["`observation, info = env.reset()`"]
    ObsReset --> StepLoop["`while not (done or truncated)`"]
    
    StepLoop --> ObsExtract["`curr_obs, curr_achgoal, curr_desgoal = observation.values()`"]
    ObsExtract --> StateConcat["`state = np.concatenate((curr_obs, curr_achgoal, curr_desgoal))`"]
    StateConcat --> ActionSelect["`action = agent.choose_action(state, False)`"]
    ActionSelect --> EnvStep["`new_observation, reward, done, truncated, _ = env.step(np.array(action))`"]
    
    EnvStep --> NewStateConcat["`new_state = np.concatenate((next_obs, next_achgoal, next_desgoal))`"]
    NewStateConcat --> RememberExp["`agent.remember(state, action, reward, new_state, done)`"]
    RememberExp --> StoreTrajectory["`Store in trajectory arrays`"]
    StoreTrajectory --> UpdateVars["`observation = new_observation, score += reward, step += 1`"]
    UpdateVars --> StepLoop
```

The episode execution maintains three critical arrays for HER processing:
- `obs_array`: Stores original observations at each timestep
- `actions_array`: Stores actions taken at each timestep  
- `new_obs_array`: Stores resulting observations after actions

Sources: [training/ddpg_her.py:24-56]()

## HER Integration

After each episode completion, the training script applies HER augmentation to generate additional training experiences:

```mermaid
graph TD
    EpisodeEnd["`Episode completed`"] --> HERCall["`her_augmentation(agent, obs_array, actions_array, new_obs_array)`"]
    HERCall --> HERLoop["`for index in range(size):`"]
    HERLoop --> KLoop["`for _ in range(k): # k=4`"]
    
    KLoop --> FutureSample["`future = np.random.randint(index, size)`"]
    FutureSample --> GoalExtract["`_, future_achgoal, _ = new_obs_array[future].values()`"]
    GoalExtract --> StateRebuild["`state = np.concatenate((obs, future_achgoal, future_achgoal))`"]
    StateRebuild --> NextStateRebuild["`next_state = np.concatenate((new_obs, future_achgoal, future_achgoal))`"]
    
    NextStateRebuild --> RewardCalc["`reward = agent.env.compute_reward(future_achgoal, future_achgoal, 1.0)`"]
    RewardCalc --> StoreAugmented["`agent.remember(state, action, reward, next_state, True)`"]
    StoreAugmented --> KLoop
```

The HER augmentation process generates 4 additional experiences per timestep (`k=4`), where future achieved goals are relabeled as desired goals, creating successful trajectory examples that accelerate learning in sparse reward environments.

Sources: [training/ddpg_her.py:59](), [utils/HER.py:4-25]()

## Optimization Process

Following HER augmentation, the agent performs multiple optimization steps to update its networks:

```mermaid
graph TD
    HERComplete["`HER augmentation completed`"] --> OptLoop["`for _ in range(opt_steps): # opt_steps=64`"]
    OptLoop --> LearnCall["`agent.learn()`"]
    
    LearnCall --> MemoryCheck["`if self.memory.counter < self.batch_size: return`"]
    MemoryCheck --> SampleBatch["`states, actions, rewards, new_states, dones = self.memory.sample(self.batch_size)`"]
    SampleBatch --> CriticLoss["`Calculate critic_loss using MSE`"]
    CriticLoss --> CriticUpdate["`Apply critic gradients`"]
    
    CriticUpdate --> ActorLoss["`Calculate actor_loss = -self.critic(states, new_actions)`"]
    ActorLoss --> ActorUpdate["`Apply actor gradients`"]
    ActorUpdate --> TargetUpdate["`self.update_parameters()`"]
    TargetUpdate --> OptLoop
```

Each optimization step performs a complete DDPG update cycle: critic loss calculation, critic network update, actor loss calculation, actor network update, and target network soft updates.

Sources: [training/ddpg_her.py:62-63](), [agents/ddpg.py:63-101]()

## Performance Tracking

The training system implements comprehensive performance monitoring to track learning progress:

```mermaid
graph TD
    EpisodeEnd["`Episode completed`"] --> ScoreAppend["`score_history.append(score)`"]
    ScoreAppend --> AvgCalc["`avg_score = np.mean(score_history[-100:])`"]
    AvgCalc --> AvgAppend["`avg_score_history.append(avg_score)`"]
    
    AvgAppend --> BestCheck["`if avg_score > best_score:`"]
    BestCheck --> BestUpdate["`best_score = avg_score`"]
    BestUpdate --> PrintMetrics["`Print episode metrics`"]
    
    PrintMetrics --> MetricsOutput["`Episode {i} steps {step} score {score:.1f} avg score {avg_score:.1f}`"]
```

The performance tracking system maintains:
- `score_history`: Complete episode score record
- `avg_score_history`: Rolling 100-episode average scores
- `best_score`: Best average score achieved during training

Sources: [training/ddpg_her.py:65-72]()

## Usage Instructions

To execute DDPG training with HER:

1. **Environment Setup**: Ensure panda-gym and all dependencies are installed
2. **Training Execution**: Run the training script directly:
   ```bash
   python training/ddpg_her.py
   ```
3. **Monitor Progress**: Training progress is printed to console showing episode number, steps, score, and average score
4. **Training Duration**: Complete training runs for 1500 episodes, typically requiring several hours depending on hardware

The training script will automatically:
- Initialize the PandaReach-v3 environment
- Create a DDPG agent with appropriate input dimensions
- Execute the complete training loop with HER augmentation
- Track and display performance metrics

Sources: [training/ddpg_her.py:8-73]()

---

# Page: TD3 Training

# TD3 Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/td3.py](agents/td3.py)
- [training/td3_her_training.py](training/td3_her_training.py)
- [utils/HER.py](utils/HER.py)

</details>



This document covers the training process for the Twin Delayed Deep Deterministic Policy Gradient (TD3) agent with Hindsight Experience Replay (HER) enhancement. The training pipeline implements the complete TD3 algorithm for robot arm control tasks in the PandaReach-v3 environment.

For information about the TD3 agent architecture and implementation details, see [TD3 Agent](#4.1). For details about the HER augmentation mechanism, see [Hindsight Experience Replay](#5.2).

## Training Overview

The TD3 training system combines the TD3 algorithm with HER to enable efficient learning in sparse reward environments. The training process is orchestrated by the `td3_her_training.py` script, which manages episode execution, experience collection, HER augmentation, and agent optimization.

```mermaid
graph TB
    TrainingScript["td3_her_training.py"]
    Environment["PandaReach-v3"]
    TD3Agent["TD3Agent"]
    HER["her_augmentation()"]
    ReplayBuffer["ReplayBuffer"]
    
    TrainingScript --> Environment
    TrainingScript --> TD3Agent
    TrainingScript --> HER
    
    TD3Agent --> ReplayBuffer
    HER --> ReplayBuffer
    
    TD3Agent --> Environment
    Environment --> TD3Agent
    
    subgraph "Training Loop"
        EpisodeExecution["Episode Execution"]
        TrajectoryCollection["Trajectory Collection"]
        HERProcessing["HER Processing"]
        AgentLearning["Agent Learning"]
    end
    
    TrainingScript --> EpisodeExecution
    EpisodeExecution --> TrajectoryCollection
    TrajectoryCollection --> HERProcessing
    HERProcessing --> AgentLearning
```

Sources: [training/td3_her_training.py:1-72](), [agents/td3.py:30-54](), [utils/HER.py:1-25]()

## Training Configuration

### Hyperparameters

The TD3 training uses the following key hyperparameters defined in the agent and training script:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `n_games` | 1500 | Total number of training episodes |
| `opt_steps` | 64 | Optimization steps per episode |
| `alpha` | 0.001 | Actor network learning rate |
| `beta` | 0.002 | Critic network learning rate |
| `gamma` | 0.99 | Discount factor |
| `tau` | 0.05 | Target network soft update rate |
| `update_actor_interval` | 2 | Delayed actor update frequency |
| `noise_factor` | 0.1 | Exploration noise standard deviation |
| `warmup` | 500 | Random action warmup period |
| `batch_size` | 256 | Training batch size |
| `max_size` | 1,000,000 | Replay buffer capacity |

Sources: [training/td3_her_training.py:9-10](), [agents/td3.py:7-28]()

### Environment Setup

The training environment uses the `PandaReach-v3` environment from the panda-gym package:

```mermaid
graph LR
    Environment["PandaReach-v3"]
    ObservationSpace["observation_space"]
    ActionSpace["action_space"]
    
    ObservationSpace --> Observation["observation"]
    ObservationSpace --> AchievedGoal["achieved_goal"]
    ObservationSpace --> DesiredGoal["desired_goal"]
    
    Environment --> ObservationSpace
    Environment --> ActionSpace
    
    StateConstruction["State Construction"]
    Observation --> StateConstruction
    AchievedGoal --> StateConstruction
    DesiredGoal --> StateConstruction
    
    StateConstruction --> ConcatenatedState["Concatenated State Vector"]
```

Sources: [training/td3_her_training.py:15-18]()

## Training Loop Structure

The main training loop executes for `n_games` episodes, with each episode following this sequence:

```mermaid
flowchart TD
    EpisodeStart["Episode Start"]
    ResetEnv["env.reset()"]
    
    EpisodeStart --> ResetEnv
    ResetEnv --> ObservationLoop
    
    subgraph "Episode Execution"
        ObservationLoop["Get Observation"]
        StateConcat["Concatenate State"]
        ChooseAction["agent.choose_action()"]
        ExecuteAction["env.step()"]
        StoreExperience["agent.remember()"]
        StoreTrajectory["Store in Arrays"]
        
        ObservationLoop --> StateConcat
        StateConcat --> ChooseAction
        ChooseAction --> ExecuteAction
        ExecuteAction --> StoreExperience
        StoreExperience --> StoreTrajectory
        StoreTrajectory --> EpisodeCheck{"done or truncated?"}
        EpisodeCheck -->|No| ObservationLoop
    end
    
    EpisodeCheck -->|Yes| HERProcessing["her_augmentation()"]
    HERProcessing --> OptimizationLoop["Optimization Loop (64 steps)"]
    OptimizationLoop --> AgentLearn["agent.learn()"]
    AgentLearn --> MetricsUpdate["Update Metrics"]
    MetricsUpdate --> NextEpisode{"More Episodes?"}
    NextEpisode -->|Yes| EpisodeStart
    NextEpisode -->|No| TrainingComplete["Training Complete"]
```

Sources: [training/td3_her_training.py:22-72]()

### Episode Execution

Each episode collects trajectory data in three arrays for HER processing:

- `obs_array`: Stores environment observations at each step
- `actions_array`: Stores agent actions at each step  
- `new_obs_array`: Stores next observations at each step

The state construction process concatenates the observation dictionary components:

```python
curr_obs, curr_achgoal, curr_desgoal = observation.values()
state = np.concatenate((curr_obs, curr_achgoal, curr_desgoal))
```

Sources: [training/td3_her_training.py:28-56]()

## HER Integration

After each episode, the training script applies HER augmentation to generate additional training experiences:

```mermaid
graph TB
    TrajectoryData["Trajectory Data"]
    ObsArray["obs_array"]
    ActionsArray["actions_array"]
    NewObsArray["new_obs_array"]
    
    TrajectoryData --> ObsArray
    TrajectoryData --> ActionsArray
    TrajectoryData --> NewObsArray
    
    HERFunction["her_augmentation()"]
    ObsArray --> HERFunction
    ActionsArray --> HERFunction
    NewObsArray --> HERFunction
    
    HERFunction --> GoalSampling["Sample Future Goals (k=4)"]
    GoalSampling --> StateRelabeling["Relabel States with New Goals"]
    StateRelabeling --> RewardComputation["Compute Reward"]
    RewardComputation --> BufferStorage["Store in Replay Buffer"]
    
    subgraph "HER Parameters"
        KValue["k = 4 (future goals per step)"]
        FutureIndex["future = random.randint(index, size)"]
        RewardValue["reward = 1.0 (goal achieved)"]
    end
```

The HER augmentation process:
1. For each step in the trajectory, sample `k=4` future goals
2. Relabel the state and next state with the future achieved goal as the desired goal
3. Compute reward using `agent.env.compute_reward()`
4. Store the augmented experience in the replay buffer

Sources: [training/td3_her_training.py:57-58](), [utils/HER.py:4-25]()

## Optimization Process

After HER augmentation, the agent performs multiple optimization steps:

```mermaid
graph LR
    OptimizationLoop["Optimization Loop"]
    AgentLearn["agent.learn()"]
    
    OptimizationLoop --> AgentLearn
    AgentLearn --> CriticUpdate["Update Twin Critics"]
    AgentLearn --> ActorUpdate["Delayed Actor Update"]
    AgentLearn --> TargetUpdate["Soft Target Update"]
    
    subgraph "Learning Components"
        BatchSampling["Sample Batch from Buffer"]
        CriticLoss["Compute Critic Losses"]
        ActorLoss["Compute Actor Loss"]
        GradientDescent["Apply Gradients"]
    end
    
    AgentLearn --> BatchSampling
    BatchSampling --> CriticLoss
    CriticLoss --> GradientDescent
    
    ActorUpdate --> ActorLoss
    ActorLoss --> GradientDescent
```

The optimization process executes `opt_steps=64` learning steps per episode, where each `learn()` call:
1. Samples a batch from the replay buffer
2. Updates both critic networks
3. Updates the actor network (delayed by `update_actor_interval=2`)
4. Performs soft updates on target networks

Sources: [training/td3_her_training.py:60-62](), [agents/td3.py:90-156]()

## Performance Monitoring

The training script tracks performance metrics throughout training:

| Metric | Description | Usage |
|--------|-------------|-------|
| `score` | Episode reward sum | Per-episode performance |
| `score_history` | All episode scores | Complete training history |
| `avg_score` | Rolling 100-episode average | Smoothed performance trend |
| `avg_score_history` | Average score history | Long-term progress tracking |
| `best_score` | Best average score achieved | Peak performance marker |

```mermaid
graph TB
    EpisodeReward["Episode Reward"]
    ScoreHistory["score_history"]
    
    EpisodeReward --> ScoreHistory
    ScoreHistory --> RollingAverage["Rolling Average (100 episodes)"]
    RollingAverage --> AvgScoreHistory["avg_score_history"]
    RollingAverage --> BestScore["best_score"]
    
    subgraph "Performance Output"
        EpisodeLog["Episode Log"]
        StepsLog["Steps Count"]
        ScoreLog["Current Score"]
        AvgLog["Average Score"]
    end
    
    RollingAverage --> EpisodeLog
    EpisodeReward --> StepsLog
    EpisodeReward --> ScoreLog
    RollingAverage --> AvgLog
```

The training outputs progress information for each episode:
```
Episode {i} steps {step} score {score:.1f} avg score {avg_score:.1f}
```

Sources: [training/td3_her_training.py:11-13](), [training/td3_her_training.py:64-71]()

## Model Persistence

The TD3 training script does not include automatic model saving, but the `TD3Agent` class provides model persistence methods:

- `save_models()`: Saves all network weights to checkpoint files
- `load_models()`: Loads network weights from checkpoint files

The saved models include:
- Actor network weights
- Twin critic network weights  
- Target network weights for all networks

Sources: [agents/td3.py:183-199]()

---

# Page: Evaluation and Demo

# Evaluation and Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/ddpg.py](agents/ddpg.py)
- [main.py](main.py)
- [utils/networks.py](utils/networks.py)

</details>



This document covers the evaluation and demonstration capabilities of the robot arm control system. It provides instructions for loading trained models, running the demonstration script, and evaluating agent performance in the PandaReach-v3 environment.

For training the models that are evaluated here, see [DDPG Training](#6.1) and [TD3 Training](#6.2). For details about the agent implementations, see [RL Agents](#4).

## Demo Script Overview

The main demonstration script is implemented in [main.py:1-46]() and provides a complete workflow for loading trained models and visualizing robot arm performance. The script creates an interactive demonstration that captures the robot's movements and generates an animated visualization.

### Demo Workflow

```mermaid
flowchart TD
    Start["Start Demo Script"] --> EnvSetup["env = gym.make('PandaReach-v3')"]
    EnvSetup --> ObsShape["Calculate obs_shape from observation_space"]
    ObsShape --> AgentInit["agent = DDPGAgent(env, input_dims)"]
    AgentInit --> LoadModels["agent.load_models()"]
    LoadModels --> ResetEnv["observation, info = env.reset()"]
    ResetEnv --> InitImages["images = [env.render()]"]
    
    InitImages --> LoopStart["for i in range(200)"]
    LoopStart --> StateConcat["state = np.concatenate((curr_obs, curr_achgoal, curr_desgoal))"]
    StateConcat --> ChooseAction["action = agent.choose_action(state)"]
    ChooseAction --> EnvStep["new_observation, reward, done, truncated, _ = env.step(action)"]
    EnvStep --> CaptureFrame["images.append(env.render())"]
    CaptureFrame --> CheckDone{"done or truncated?"}
    
    CheckDone -->|Yes| ResetLoop["env.reset()"]
    CheckDone -->|No| LoopCheck{"More steps?"}
    ResetLoop --> LoopCheck
    LoopCheck -->|Yes| StateConcat
    LoopCheck -->|No| CloseEnv["env.close()"]
    
    CloseEnv --> SaveAnim["write_apng('anim.png', images, delay=60)"]
    SaveAnim --> ShowAnim["Image(filename='anim.png')"]
    ShowAnim --> End["Demo Complete"]
```

Sources: [main.py:1-46]()

## Model Loading and Evaluation

### Model Loading Architecture

The system supports loading pre-trained models through the agent's `load_models()` method. The following diagram shows the model loading process and file structure:

```mermaid
graph TB
    subgraph "Agent Interface"
        DDPGAgent["DDPGAgent"]
        LoadModels["load_models()"]
    end
    
    subgraph "Network Components"
        Actor["ActorNetwork"]
        Critic["CriticNetwork"] 
        TargetActor["TargetActorNetwork"]
        TargetCritic["TargetCriticNetwork"]
    end
    
    subgraph "Checkpoint Files"
        ActorCkp["ckp/ddpg/actor.h5"]
        CriticCkp["ckp/ddpg/critic.h5"]
        TargetActorCkp["ckp/ddpg/target_actor.h5"]
        TargetCriticCkp["ckp/ddpg/target_critic.h5"]
    end
    
    DDPGAgent --> LoadModels
    LoadModels --> Actor
    LoadModels --> Critic
    LoadModels --> TargetActor
    LoadModels --> TargetCritic
    
    Actor --> ActorCkp
    Critic --> CriticCkp
    TargetActor --> TargetActorCkp
    TargetCritic --> TargetCriticCkp
```

Sources: [agents/ddpg.py:127-132](), [utils/networks.py:11-32]()

### Evaluation Mode

The agent's `choose_action()` method supports an evaluation mode that disables exploration noise for deterministic policy evaluation:

| Parameter | Training Mode | Evaluation Mode |
|-----------|---------------|-----------------|
| `evaluate` | `False` | `True` |
| Noise | Added via `tf.random.normal()` | Disabled |
| Action Selection | Stochastic | Deterministic |

The evaluation mode is implemented in [agents/ddpg.py:51-57]() where the `evaluate` parameter controls whether exploration noise is added to the action output.

Sources: [agents/ddpg.py:51-57]()

## Running the Demonstration

### Environment Setup

The demonstration script configures the PandaReach-v3 environment with specific parameters:

```python
env = gym.make("PandaReach-v3", render_mode="rgb_array")
```

The observation space is flattened by concatenating three components:
- `observation`: Current robot state
- `achieved_goal`: Current end-effector position  
- `desired_goal`: Target position to reach

This creates the input dimensions for the agent: [main.py:8-10]()

### Agent Configuration

The demo script instantiates a DDPGAgent with the calculated observation dimensions:

```python
agent = DDPGAgent(env=env, input_dims=obs_shape)
```

The agent is then loaded with pre-trained weights using `agent.load_models()`, which loads all four network components (actor, critic, target_actor, target_critic).

Sources: [main.py:7-15]()

### Execution Loop

The main execution loop runs for 200 steps and performs the following sequence:

1. **State Processing**: Extract and concatenate observation components [main.py:25-26]()
2. **Action Selection**: Use the trained agent to select actions [main.py:29]()
3. **Environment Step**: Execute the action and receive new state [main.py:32]()
4. **Frame Capture**: Store the rendered frame for animation [main.py:33]()
5. **Episode Management**: Reset environment when episode terminates [main.py:36-38]()

Sources: [main.py:24-39]()

## Animation Generation

### Frame Capture and Storage

The demonstration captures frames using the environment's `render()` method in RGB array mode. Frames are stored in a list throughout the execution:

```python
images = [env.render()]  # Initial frame
# During execution:
images.append(env.render())  # Capture each step
```

### Animation Export

The captured frames are exported as an animated PNG using the `numpngw` library:

```python
write_apng("anim.png", images, delay=60)
```

The `delay=60` parameter sets the frame duration to 60 milliseconds, providing smooth animation playback. The animation can be displayed using `IPython.display.Image()`.

Sources: [main.py:19-20](), [main.py:33](), [main.py:43-45]()

## Evaluation Metrics

### Performance Assessment

The system evaluates agent performance through several implicit metrics during demonstration:

| Metric | Description | Implementation |
|--------|-------------|----------------|
| Success Rate | Whether robot reaches target position | Episode termination via `done` flag |
| Step Efficiency | Number of steps to reach goal | Loop counter and episode resets |
| Action Smoothness | Consistency of action selection | Deterministic policy evaluation |

### Model Persistence

The checkpoint system ensures trained models can be reliably loaded for evaluation:

```mermaid
graph LR
    subgraph "Training Phase"
        Training["Agent Training"]
        SaveModels["save_models()"]
    end
    
    subgraph "Evaluation Phase"  
        LoadModels["load_models()"]
        Demo["Demo Execution"]
    end
    
    subgraph "Checkpoint Directory"
        CkpDir["ckp/ddpg/"]
        NetworkFiles["actor.h5, critic.h5, target_actor.h5, target_critic.h5"]
    end
    
    Training --> SaveModels
    SaveModels --> CkpDir
    CkpDir --> NetworkFiles
    NetworkFiles --> LoadModels
    LoadModels --> Demo
```

Sources: [agents/ddpg.py:120-132](), [utils/networks.py:11](), [utils/networks.py:32]()

---

# Page: Technical Reference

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