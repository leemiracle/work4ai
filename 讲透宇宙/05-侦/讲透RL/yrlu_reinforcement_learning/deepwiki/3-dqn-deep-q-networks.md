<!-- source: DeepWiki mcp.deepwiki.com · repo yrlu/reinforcement_learning · page 3 DQN (Deep Q-Networks) · fetched 2026-12-07 -->

# DQN (Deep Q-Networks)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DQN/README.md](DQN/README.md)
- [DQN/cartpole_dqn.py](DQN/cartpole_dqn.py)
- [DQN/dqn.py](DQN/dqn.py)

</details>



This document covers the Deep Q-Network (DQN) implementation for discrete action reinforcement learning tasks. The DQN system provides a value-based learning approach using neural networks to approximate Q-values, specifically designed for environments with discrete action spaces like CartPole-v0.

For continuous control tasks, see [DDPG (Deep Deterministic Policy Gradient)](#4). For policy-based methods, see [Policy Gradient Methods](#5). For the experience replay mechanism used by DQN, see [Experience Replay System](#3.1).

## DQN System Architecture

The DQN implementation consists of three primary components: the `DQNAgent` class that implements the core algorithm, the experience replay system for stable training, and the CartPole-specific training orchestration.

```mermaid
graph TB
    subgraph "DQN Core Components"
        DQNAgent["DQNAgent Class<br/>dqn.py"]
        QNetwork["Q-Network<br/>2-layer FC"]
        ActionSelection["Epsilon-Greedy<br/>Action Selection"]
    end
    
    subgraph "Training Infrastructure" 
        TrainLoop["train() Function<br/>cartpole_dqn.py"]
        ExpReplay["ExpReplay<br/>exp_replay module"]
        Environment["CartPole-v0<br/>OpenAI Gym"]
    end
    
    subgraph "Neural Network Architecture"
        StateInput["state_input<br/>[None, 4]"]
        HiddenLayer1["fc1<br/>n_hidden_1 units"]
        HiddenLayer2["fc2<br/>n_hidden_2 units"] 
        QValues["q_values<br/>[None, action_size]"]
    end
    
    DQNAgent --> QNetwork
    QNetwork --> ActionSelection
    TrainLoop --> DQNAgent
    TrainLoop --> ExpReplay
    TrainLoop --> Environment
    
    StateInput --> HiddenLayer1
    HiddenLayer1 --> HiddenLayer2
    HiddenLayer2 --> QValues
    
    DQNAgent --> StateInput
```

Sources: [DQN/dqn.py:19-147](), [DQN/cartpole_dqn.py:1-143]()

## DQN Training Process Flow

The training process follows the standard DQN algorithm with experience replay, epsilon-greedy exploration, and Q-learning updates.

```mermaid
flowchart TD
    Init["Initialize DQNAgent<br/>epsilon=1.0, lr=0.001"]
    ResetEnv["env.reset()<br/>CartPole-v0"]
    
    EpsilonGreedy["agent.get_action()<br/>epsilon-greedy selection"]
    StepEnv["env.step(action)<br/>get next_state, reward, done"]
    StoreExp["exprep.add_step()<br/>store Step transition"]
    
    CheckDone{"Episode<br/>Complete?"}
    EpsilonDecay["agent.epsilon_decay()<br/>linear decay"]
    LearnEpoch["agent.learn_epoch()<br/>batch learning"]
    
    SampleBatch["exprep.sample()<br/>random batch"]
    ComputeTarget["target_q = reward + gamma * max(Q_next)<br/>TD target"]
    UpdateQ["minimize TD-error<br/>AdamOptimizer"]
    
    Init --> ResetEnv
    ResetEnv --> EpsilonGreedy
    EpsilonGreedy --> StepEnv
    StepEnv --> StoreExp
    StoreExp --> CheckDone
    
    CheckDone -->|No| EpsilonGreedy
    CheckDone -->|Yes| EpsilonDecay
    EpsilonDecay --> LearnEpoch
    
    LearnEpoch --> SampleBatch
    SampleBatch --> ComputeTarget
    ComputeTarget --> UpdateQ
    UpdateQ --> ResetEnv
```

Sources: [DQN/cartpole_dqn.py:46-66](), [DQN/dqn.py:107-146]()

## DQNAgent Class Implementation

The `DQNAgent` class implements the core DQN algorithm with a fully-connected neural network architecture for Q-value approximation.

### Network Architecture

| Layer | Type | Input Shape | Output Shape | Activation |
|-------|------|-------------|--------------|------------|
| state_input | Placeholder | [None, 4] | [None, 4] | - |
| fc1 | Fully Connected | [None, 4] | [None, n_hidden_1] | ReLU |
| fc2 | Fully Connected | [None, n_hidden_1] | [None, n_hidden_2] | ReLU |
| q_values | Fully Connected | [None, n_hidden_2] | [None, action_size] | Linear |

### Key Methods

**`__init__()`** - Initializes the DQN agent with hyperparameters and builds the Q-network
- Parameters: `epsilon`, `epsilon_anneal`, `end_epsilon`, `lr`, `gamma`, `state_size`, `action_size`
- Calls `_build_qnet()` to construct the neural network

**`_build_qnet()`** - Constructs the Q-network using TensorFlow operations
- Creates placeholders: `state_input`, `action`, `target_q`
- Builds 2-layer fully connected network using `tf_utils.fc()`
- Defines loss as mean squared TD-error: `tf.reduce_mean(tf.square(tf.subtract(target_q, q_value_pred)))`

**`get_action()`** - Implements epsilon-greedy action selection
- Returns random action with probability `epsilon`
- Otherwise returns `get_optimal_action(state)`

**`learn_batch()`** - Performs Q-learning update on a batch of transitions
- Computes target Q-values: `reward + gamma * max(Q_next) * (1 - done)`
- Minimizes TD-error using `AdamOptimizer`

Sources: [DQN/dqn.py:19-147]()

## Training Configuration

The CartPole DQN implementation uses the following hyperparameter configuration:

### Hyperparameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `EPSILON` | 1.0 | Initial exploration rate |
| `EPSILON_DECAY` | 0.01 | Linear decay per episode |
| `END_EPSILON` | 0.1 | Minimum exploration rate |
| `LEARNING_RATE` | 0.001 | Adam optimizer learning rate |
| `DISCOUNT_FACTOR` | 0.9 | Future reward discount (gamma) |
| `BATCH_SIZE` | 32 | Experience replay batch size |
| `MEM_SIZE` | 10,000 | Experience replay buffer size |
| `START_MEM` | 100 | Minimum experiences before learning |
| `EPOCH_SIZE` | 100 | Training steps per episode |

### Network Architecture

| Parameter | Value | Description |
|-----------|-------|-------------|
| `STATE_SIZE` | [4] | CartPole state dimensions |
| `ACTION_SIZE` | 2 | Discrete actions (left/right) |
| `n_hidden_1` | 10 | First hidden layer units |
| `n_hidden_2` | 10 | Second hidden layer units |

Sources: [DQN/cartpole_dqn.py:25-37](), [DQN/cartpole_dqn.py:75-77]()

## Experience Replay Integration

The DQN implementation integrates with the experience replay system to provide stable training through decorrelated batch sampling.

```mermaid
graph LR
    subgraph "Experience Collection"
        Step["Step Transition<br/>cur_step, action, next_step, reward, done"]
        AddStep["exprep.add_step()<br/>store in circular buffer"]
    end
    
    subgraph "Batch Learning"
        Sample["exprep.sample()<br/>random batch of size 32"]
        QTarget["Compute target_q<br/>reward + gamma * max(Q_next)"]
        TDError["Minimize TD-error<br/>MSE loss"]
    end
    
    Step --> AddStep
    AddStep --> Sample
    Sample --> QTarget
    QTarget --> TDError
```

The experience replay buffer (`ExpReplay`) is initialized with:
- `mem_size=10,000` - Maximum buffer capacity
- `start_mem=100` - Minimum experiences before sampling
- `batch_size=32` - Batch size for learning
- `state_size=[4]` - CartPole observation dimensions

Sources: [DQN/cartpole_dqn.py:69](), [DQN/cartpole_dqn.py:54-58]()

## Model Persistence and Visualization

The DQN training system includes model checkpointing and training progress visualization.

### Model Saving/Loading
- Model saved to `MODEL_PATH = MODEL_DIR + 'model'` using `tf.train.Saver`
- Experience replay buffer persisted as `MEMORY_PATH = MODEL_DIR + 'memory.p'` using `pickle`
- Supports resuming training with `--train` flag when model exists

### Training Visualization
- Plots episode length over training episodes
- Computes rolling average over 10-episode windows
- Displays training progress with matplotlib: `plt.plot(np.linspace(0, len(history), len(avg_reward)), avg_reward)`

Sources: [DQN/cartpole_dqn.py:80-101](), [DQN/cartpole_dqn.py:110-119]()

## Usage and Results

The DQN implementation can be executed with the following command-line interface:

```bash
python cartpole_dqn.py --device=cpu --episodes=150 --model_dir=cartpole-model
```

### Command Line Arguments
- `--device` - Compute device selection (cpu/gpu)  
- `--episodes` - Number of training episodes
- `--model_dir` - Directory for model checkpoints
- `--train` - Resume training from existing model

The system trains on CartPole-v0 with a success metric of episode length, aiming to balance the pole for the maximum 300 timesteps per episode.

Sources: [DQN/cartpole_dqn.py:14-19](), [DQN/README.md:1-14]()

---

