<!-- source: DeepWiki mcp.deepwiki.com · repo keon/deep-q-learning · page 4 Training and Environment Integration · fetched 2026-12-07 -->

# Training and Environment Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ddqn.py](ddqn.py)
- [dqn.py](dqn.py)

</details>



This document covers how DQN and DDQN agents interact with OpenAI Gym environments during training, including the training loop structure, state/action handling, reward systems, and episode management. For information about the underlying agent architectures and neural network implementations, see [Core Algorithm Implementations](#2). For details about model saving and loading during training, see [Model Persistence and Checkpoints](#5).

## Environment Configuration

Both DQN and DDQN implementations use the CartPole-v1 environment from OpenAI Gym as their training environment. The environment setup follows a consistent pattern across implementations.

### CartPole-v1 Environment Setup

The environment initialization extracts key parameters that define the agent's interaction space:

| Parameter | Description | Code Reference |
|-----------|-------------|----------------|
| `state_size` | Observation space dimensions (4 for CartPole) | `env.observation_space.shape[0]` |
| `action_size` | Available discrete actions (2 for CartPole) | `env.action_space.n` |
| Environment Instance | CartPole-v1 gym environment | `gym.make('CartPole-v1')` |

**Environment State Space (CartPole-v1):**
- Cart position (x)
- Cart velocity (x_dot) 
- Pole angle (theta)
- Pole angular velocity (theta_dot)

**Environment Action Space:**
- Action 0: Push cart left
- Action 1: Push cart right

Sources: [dqn.py:64-66](), [ddqn.py:90-92]()

## Training Loop Architecture

The training process follows a nested loop structure with episode-level and timestep-level processing. The architecture differs between DQN and DDQN implementations in terms of episode count and target model management.

### Training Loop Structure

```mermaid
graph TD
    Start["Training Start"] --> EpisodeLoop["Episode Loop"]
    EpisodeLoop --> ResetEnv["env.reset()"]
    ResetEnv --> ReshapeState["Reshape state for NN input"]
    ReshapeState --> TimeLoop["Timestep Loop (max 500)"]
    
    TimeLoop --> AgentAct["agent.act(state)"]
    AgentAct --> EnvStep["env.step(action)"]
    EnvStep --> ProcessReward["Process reward signal"]
    ProcessReward --> Memorize["agent.memorize()"]
    Memorize --> CheckDone{"Episode done?"}
    
    CheckDone -->|No| CheckMemory{"Memory > batch_size?"}
    CheckMemory -->|Yes| Replay["agent.replay(batch_size)"]
    CheckMemory -->|No| UpdateState["state = next_state"]
    Replay --> UpdateState
    UpdateState --> TimeLoop
    
    CheckDone -->|Yes| EpisodeEnd["Episode End Processing"]
    EpisodeEnd --> UpdateTarget{"DDQN: Update target model"}
    UpdateTarget --> PrintStats["Print episode statistics"]
    PrintStats --> CheckComplete{"All episodes done?"}
    
    CheckComplete -->|No| EpisodeLoop
    CheckComplete -->|Yes| TrainingEnd["Training Complete"]
```

### Episode Configuration

| Implementation | Episodes | Batch Size | Max Timesteps |
|----------------|----------|------------|---------------|
| DQN | 1000 | 32 | 500 |
| DDQN | 5000 | 32 | 500 |

Sources: [dqn.py:10,70,75](), [ddqn.py:13,96,101]()

## State and Action Processing

### State Handling

Both implementations process environment states consistently to match neural network input requirements:

```mermaid
graph LR
    EnvState["Environment State<br/>(4-dimensional array)"] --> Reshape["np.reshape(state, [1, state_size])"]
    Reshape --> NNInput["Neural Network Input<br/>(1, 4) shape"]
    NNInput --> AgentAct["agent.act()"]
    AgentAct --> ActionValue["Action Selection<br/>(0 or 1)"]
```

State reshaping occurs at two points:
- Initial state after `env.reset()`: [dqn.py:74](), [ddqn.py:100]()
- Next state after `env.step()`: [dqn.py:80](), [ddqn.py:111]()

### Action Selection Process

The `DQNAgent.act()` method implements epsilon-greedy action selection:

1. **Exploration**: Random action if `random.rand() <= epsilon`
2. **Exploitation**: Action with highest Q-value from neural network prediction

Sources: [dqn.py:37-41](), [ddqn.py:61-65]()

## Reward Systems

The implementations use different reward shaping strategies to guide agent learning.

### DQN Reward System

DQN uses simple binary reward modification:
- Standard environment reward when episode continues
- Penalty of -10 when episode terminates early

```python
reward = reward if not done else -10
```

### DDQN Custom Reward Function

DDQN implements a sophisticated reward function based on cart position and pole angle:

```mermaid
graph TD
    NextState["next_state from env.step()"] --> ExtractComponents["Extract x, x_dot, theta, theta_dot"]
    ExtractComponents --> CalcR1["r1 = (x_threshold - abs(x)) / x_threshold - 0.8"]
    ExtractComponents --> CalcR2["r2 = (theta_threshold - abs(theta)) / theta_threshold - 0.5"]
    CalcR1 --> CombineRewards["reward = r1 + r2"]
    CalcR2 --> CombineRewards
    CombineRewards --> MemorizeExperience["Store in experience buffer"]
```

**DDQN Reward Components:**
- `r1`: Cart position reward (closer to center = higher reward)
- `r2`: Pole angle reward (more vertical = higher reward)
- Uses environment thresholds: `env.x_threshold`, `env.theta_threshold_radians`

Sources: [dqn.py:79](), [ddqn.py:106-109]()

## Experience Management and Replay

### Memory Storage

Both implementations store experiences using the same tuple structure:
```
(state, action, reward, next_state, done)
```

The `memorize()` method adds experiences to a deque with maximum length of 2000.

### Replay Training

Experience replay occurs when memory buffer exceeds batch size:

```mermaid
graph TD
    CheckMemory{"len(agent.memory) > batch_size"} -->|Yes| SampleBatch["random.sample(memory, batch_size)"]
    SampleBatch --> ProcessExperiences["Process each experience tuple"]
    ProcessExperiences --> UpdateModel["model.fit() for each sample"]
    UpdateModel --> DecayEpsilon["Decay epsilon if > epsilon_min"]
    CheckMemory -->|No| ContinueTraining["Continue training loop"]
```

**Replay Timing:**
- Occurs every timestep when sufficient memory available
- Batch size: 32 experiences per replay session

Sources: [dqn.py:87-88](), [ddqn.py:119-120]()

## DDQN Target Model Management

DDQN includes additional target model synchronization that occurs at episode boundaries:

### Target Model Update Process

```mermaid
graph LR
    EpisodeDone["Episode Complete"] --> UpdateTarget["agent.update_target_model()"]
    UpdateTarget --> CopyWeights["target_model.set_weights(model.get_weights())"]
    CopyWeights --> NextEpisode["Start Next Episode"]
```

**Target Model Functions:**
- `update_target_model()`: Copies main model weights to target model
- Called once per episode completion in DDQN training loop

Sources: [ddqn.py:115](), [ddqn.py:54-56]()

## Training Statistics and Monitoring

Both implementations provide episode-level training statistics during execution:

**Logged Information:**
- Current episode number and total episodes
- Episode score (timesteps survived)
- Current epsilon value (exploration rate)

**Output Format:**
```
episode: {current}/{total}, score: {timesteps}, e: {epsilon:.2f}
```

Sources: [dqn.py:84-85](), [ddqn.py:116-117]()

---

