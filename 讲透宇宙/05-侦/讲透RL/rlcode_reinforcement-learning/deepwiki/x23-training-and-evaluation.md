<!-- source: DeepWiki mcp.deepwiki.com · repo rlcode/reinforcement-learning · extra page Training and Evaluation · fetched 2026-12-07 -->

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [2-cartpole/1-dqn/cartpole_dqn.py](2-cartpole/1-dqn/cartpole_dqn.py)
- [2-cartpole/2-double-dqn/cartpole_ddqn.py](2-cartpole/2-double-dqn/cartpole_ddqn.py)
- [2-cartpole/4-actor-critic/save_graph/cartpole_a2c.png](2-cartpole/4-actor-critic/save_graph/cartpole_a2c.png)
- [2-cartpole/4-actor-critic/save_model/cartpole_actor.h5](2-cartpole/4-actor-critic/save_model/cartpole_actor.h5)
- [2-cartpole/4-actor-critic/save_model/cartpole_critic.h5](2-cartpole/4-actor-critic/save_model/cartpole_critic.h5)
- [2-cartpole/5-a3c/cartpole_a3c.py](2-cartpole/5-a3c/cartpole_a3c.py)
- [3-atari/1-breakout/breakout_ddqn.py](3-atari/1-breakout/breakout_ddqn.py)
- [3-atari/1-breakout/breakout_dqn.py](3-atari/1-breakout/breakout_dqn.py)
- [3-atari/1-breakout/breakout_dueling_ddqn.py](3-atari/1-breakout/breakout_dueling_ddqn.py)
- [3-atari/1-breakout/save_model/breakout_dqn.h5](3-atari/1-breakout/save_model/breakout_dqn.h5)
- [README.md](README.md)
- [images/Reinforcement-Learning.png](images/Reinforcement-Learning.png)
- [requirements.txt](requirements.txt)

</details>



This document explains the training and evaluation processes used across the reinforcement learning algorithms implemented in the repository. It covers the general training loops, evaluation metrics, environment-specific considerations, and common patterns for monitoring agent performance.

The focus is on how models are trained and evaluated across different environments (Grid World, CartPole, Atari), rather than the details of specific algorithms which are covered in their respective wiki pages.

## Common Training Pipeline

All reinforcement learning implementations in this repository follow a similar high-level training structure, though specific details vary depending on the algorithm and environment.

```mermaid
flowchart TD
    subgraph "Training Loop"
        A["Initialize Environment"] --> B["Reset Environment"]
        B --> C["Agent Takes Action"]
        C --> D["Environment Returns Next State, Reward, Done"]
        D --> E["Store Experience"]
        E --> F["Train Agent"]
        F --> G["Update Metrics"]
        G --> H{"Episode Done?"}
        H -- "No" --> C
        H -- "Yes" --> I["Update Target Network\n(if applicable)"]
        I --> J["Log Performance"]
        J --> K{"Stop Criteria Met?"}
        K -- "No" --> B
        K -- "Yes" --> L["Save Model"]
    end
```

The training process typically consists of:

1. **Environment Initialization**: Set up the environment with appropriate parameters
2. **Experience Collection**: Interact with the environment to collect state, action, reward, next state tuples
3. **Agent Training**: Update the agent's policy or value function based on collected experience
4. **Performance Evaluation**: Track metrics to evaluate agent progress
5. **Model Saving**: Periodically save the trained model

Sources: [2-cartpole/1-dqn/cartpole_dqn.py:124-169](), [3-atari/1-breakout/breakout_dqn.py:188-275]()

## Agent Components and Interactions

The core components involved in training vary based on the algorithm type (value-based vs. policy-based) but typically involve these key elements:

```mermaid
flowchart TD
    subgraph "Agent Components"
        P["Policy/Value Network"] <--> M["Memory/Buffer"]
        P <--> T["Target Network\n(if DQN variants)"]
        P --> A["Action Selection Mechanism"]
    end

    subgraph "Environment Interactions"
        A --> E["Environment"]
        E --> R["Rewards"]
        E --> S["Next States"]
        R --> M
        S --> M
    end

    subgraph "Training Process"
        M --> B["Batch Sampling"]
        B --> L["Loss Calculation"]
        L --> U["Network Update"]
        U --> P
    end

    subgraph "Evaluation"
        P --> ME["Performance Metrics"]
        ME --> V["Visualization/Logging"]
    end
```

Sources: [2-cartpole/1-dqn/cartpole_dqn.py:17-111](), [3-atari/1-breakout/breakout_ddqn.py:17-183]()

## Training Parameters

Training hyperparameters are critical for successful learning. The key parameters used across implementations include:

| Parameter | Description | Grid World | CartPole | Atari |
|-----------|-------------|------------|----------|-------|
| Learning Rate | Step size for model updates | Algorithm dependent | 0.001 | 0.00025 |
| Discount Factor | Weight for future rewards | 0.9 | 0.99 | 0.99 |
| Epsilon Start | Initial exploration rate | Algorithm dependent | 1.0 | 1.0 |
| Epsilon End | Final exploration rate | Algorithm dependent | 0.01 | 0.1 |
| Epsilon Decay | Rate of exploration decrease | Algorithm dependent | 0.999 | Linear over steps |
| Batch Size | Samples per training step | N/A (tabular) | 64 | 32 |
| Memory Size | Experience replay buffer size | N/A (tabular) | 2000 | 400000 |
| Target Update Frequency | Steps between target updates | N/A | Every episode | Every 10000 steps |
| Episodes | Total training episodes | Algorithm dependent | 300 | 50000 |

Sources: [2-cartpole/1-dqn/cartpole_dqn.py:26-36](), [3-atari/1-breakout/breakout_dqn.py:24-36]()

## Evaluation Metrics

The repository uses several metrics to evaluate the performance of reinforcement learning agents:

```mermaid
flowchart LR
    subgraph "Performance Metrics"
        R["Episode Reward/Score"] --> P["Learning Progress"]
        L["Training Loss"] --> P
        Q["Average Q-Values"] --> P
        D["Episode Duration"] --> P
        E["Exploration Rate\n(Epsilon)"] --> P
    end

    subgraph "Visualization Methods"
        P --> PL["Matplotlib Plots"]
        P --> TB["TensorBoard\n(for Deep RL)"]
        P --> PR["Terminal Progress\nReporting"]
    end
```

Common evaluation metrics include:

1. **Episode Reward/Score**: The total reward accumulated in an episode (primary performance indicator)
2. **Episode Duration**: Number of steps the agent survives (especially relevant for CartPole)
3. **Average Max Q-Value**: Average of maximum Q-values (measures value estimation quality)
4. **Training Loss**: Loss during network updates (measures learning stability)
5. **Exploration Rate**: Current epsilon value (tracks exploration vs. exploitation)

Sources: [2-cartpole/1-dqn/cartpole_dqn.py:153-160](), [3-atari/1-breakout/breakout_dqn.py:152-169]()

## Environment-Specific Training Approaches

### Grid World

For Grid World environments, training is typically simpler with tabular methods:

- No neural networks required for basic methods (except Deep SARSA and REINFORCE)
- Direct value function or policy updates
- Simpler exploration strategies
- Explicit state space representation

### CartPole

CartPole training focuses on:

- Episode termination handling: Special reward handling when episodes end
- Fixed evaluation criteria: Training stops when mean score exceeds 490 over 10 episodes
- Simple observation space: 4 state variables requiring minimal preprocessing
- Shorter training (300 episodes typical)

```python
# CartPole training evaluation logic
if np.mean(scores[-min(10, len(scores)):]) > 490:
    sys.exit()  # Training complete
```

Sources: [2-cartpole/1-dqn/cartpole_dqn.py:164-165](), [2-cartpole/2-double-dqn/cartpole_ddqn.py:170-171]()

### Atari

Atari environments require more complex training approaches:

```mermaid
flowchart TD
    subgraph "Atari-Specific Pipeline"
        O["Environment Observation\n(210x160x3 RGB)"] --> P["Pre-processing\n(resize to 84x84, grayscale)"]
        P --> F["Frame Stacking\n(4 frames history)"]
        F --> A["Action Selection"]
        A --> E["Environment Step"]
        E --> R["Reward Clipping\n(-1 to 1)"]
        E --> L["Life Handling\n(dead vs. done)"]
        R --> S["Store Experience"]
        L --> S
        S --> T["Train Network"]
    end
```

Key considerations for Atari:

1. **Observation Preprocessing**:
   - Convert RGB to grayscale
   - Resize from 210x160 to 84x84
   - Stack 4 consecutive frames to capture motion

2. **Action Space Handling**:
   - Map internal actions to environment-specific actions

3. **Reward Engineering**:
   - Clip rewards to range [-1, 1]
   - Handle life loss as terminal states for training

4. **Training Optimization**:
   - Huber loss for stability
   - No-op actions at start to avoid deterministic beginnings
   - Longer training (50,000 episodes typical)

Sources: [3-atari/1-breakout/breakout_dqn.py:174-177](), [3-atari/1-breakout/breakout_dqn.py:197-225]()

## TensorBoard Integration

For deep reinforcement learning agents, TensorBoard is used to visualize training progress:

```mermaid
flowchart LR
    subgraph "TensorBoard Metrics"
        R["Episode Reward"] --> TB["TensorBoard"]
        Q["Average Max Q-Value"] --> TB
        D["Episode Duration"] --> TB
        L["Average Loss"] --> TB
    end
    
    TB --> VIZ["Visualization Dashboard"]
```

The setup typically includes:

1. Create summary placeholders for metrics
2. Define update operations
3. Create summary writers
4. Periodically update and write summaries during training

```python
# Summary setup for TensorBoard
tf.summary.scalar('Total Reward/Episode', episode_total_reward)
tf.summary.scalar('Average Max Q/Episode', episode_avg_max_q)
tf.summary.scalar('Duration/Episode', episode_duration)
tf.summary.scalar('Average Loss/Episode', episode_avg_loss)
```

Sources: [3-atari/1-breakout/breakout_dqn.py:151-169](), [3-atari/1-breakout/breakout_ddqn.py:165-183]()

## Model Saving and Loading

Models are saved periodically during training and can be loaded for evaluation or continued training:

```mermaid
flowchart TD
    subgraph "Model Management"
        T["Training Loop"] --> C{"Checkpoint\nInterval?"}
        C -- "Yes" --> S["Save Model Weights"]
        C -- "No" --> T
        S --> P["Model Files\n(.h5 format)"]
        
        P --> L["Load Model\n(for evaluation\nor continued training)"]
    end
```

Key patterns:

1. **Periodic Saving**:
   - CartPole: Every 50 episodes
   - Atari: Every 1000 episodes

2. **Load Model Flag**:
   - Boolean flag to control loading pre-trained models

3. **File Structure**:
   - Models saved in `./save_model/` directory
   - Environment and algorithm-specific naming

Sources: [2-cartpole/1-dqn/cartpole_dqn.py:168-169](), [3-atari/1-breakout/breakout_dqn.py:274-275](), [3-atari/1-breakout/breakout_ddqn.py:273-274]()

## Training and Evaluation Patterns

### Memory Management

Experience replay is critical for deep RL algorithms:

```mermaid
flowchart LR
    subgraph "Experience Replay"
        E["Experiences\n(s, a, r, s', done)"] --> M["Memory Buffer"]
        M --> S["Sample Batch"]
        S --> T["Training Update"]
        T --> N["Neural Network"]
        N --> A["Action Selection"]
        A --> E
    end
```

Implementation patterns:

1. **Memory Buffer**: Uses `deque` with maxlen to automatically discard old experiences
2. **Memory Initialization**: Collect experiences before starting training
3. **Batch Sampling**: Random sampling to break correlations between consecutive samples

Sources: [2-cartpole/1-dqn/cartpole_dqn.py:36](), [3-atari/1-breakout/breakout_dqn.py:35]()

### Target Network Updates

For stable learning in value-based methods:

```mermaid
flowchart TD
    subgraph "Target Network Update"
        M["Main Network"] --> U{"Update Interval\nReached?"}
        U -- "Yes" --> C["Copy Weights"]
        C --> T["Target Network"]
        U -- "No" --> M
        
        T --> Q["Q-Target\nCalculation"]
        M --> A["Action\nSelection"]
    end
```

Update strategies:
- CartPole: Update after each episode
- Atari: Update every fixed number of steps (e.g., 10,000)

Sources: [2-cartpole/1-dqn/cartpole_dqn.py:63-64](), [3-atari/1-breakout/breakout_dqn.py:94-95]()

## Conclusion

Training and evaluation follow consistent patterns across the repository with environment-specific adaptations. The common elements include:

1. Episodic training loops
2. Experience collection and replay
3. Neural network updates
4. Performance metric tracking
5. Periodic model saving
6. Environment-specific preprocessing and reward handling

Understanding these common patterns allows for more efficient experimentation with different algorithms and environments.

Sources: [2-cartpole/1-dqn/cartpole_dqn.py](), [3-atari/1-breakout/breakout_dqn.py](), [3-atari/1-breakout/breakout_ddqn.py](), [3-atari/1-breakout/breakout_dueling_ddqn.py]()

---

