<!-- source: DeepWiki mcp.deepwiki.com · repo rlcode/reinforcement-learning · extra page Practical Tips and Best Practices · fetched 2026-12-07 -->

# Practical Tips and Best Practices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [1-grid-world/1-policy-iteration/environment.py](1-grid-world/1-policy-iteration/environment.py)
- [1-grid-world/2-value-iteration/environment.py](1-grid-world/2-value-iteration/environment.py)
- [1-grid-world/3-monte-carlo/environment.py](1-grid-world/3-monte-carlo/environment.py)
- [1-grid-world/3-monte-carlo/mc_agent.py](1-grid-world/3-monte-carlo/mc_agent.py)
- [1-grid-world/4-sarsa/environment.py](1-grid-world/4-sarsa/environment.py)
- [1-grid-world/4-sarsa/sarsa_agent.py](1-grid-world/4-sarsa/sarsa_agent.py)
- [1-grid-world/5-q-learning/environment.py](1-grid-world/5-q-learning/environment.py)
- [1-grid-world/README.md](1-grid-world/README.md)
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



This page provides essential guidelines for effectively using, modifying, and extending the reinforcement learning implementations in this repository. Whether you're experimenting with existing algorithms or developing new ones, these recommendations will help you achieve better results and avoid common pitfalls in reinforcement learning.

For information about specific algorithm implementations, refer to the respective environment pages: [Grid World Environment](#4), [CartPole Environment](#5), [Atari Environments](#6), or [MountainCar Environment](#7).

## Environment Setup

### Dependencies and Installation

The repository has specific version requirements to ensure compatibility across all implementations:

| Dependency | Version |
|------------|---------|
| Python     | 3.5     |
| TensorFlow | 1.0.0   |
| Keras      | 2.0.3   |
| numpy      | 1.12.1  |
| pandas     | 0.19.2  |
| matplotlib | 2.0.0   |
| Pillow     | 4.1.0   |
| gym        | 0.8.1   |
| h5py       | 2.7.0   |
| scikit-image | 0.13.0 |

Install all dependencies at once using:

```bash
pip install -r requirements.txt
```

Sources: [README.md:22-26](), [requirements.txt:1-9]()

### Hardware Considerations

For optimal performance:

- **Basic algorithms** (Policy Iteration, Q-Learning): CPU is sufficient
- **Deep RL algorithms** (DQN, A3C): GPU acceleration is recommended, especially for Atari environments
- **Memory requirements**: Atari implementations can consume several GB of RAM due to the replay buffer

## Algorithm Selection Guidelines

### Algorithm-Environment Compatibility

```mermaid
flowchart TD
    subgraph "Environment Types"
        E1["Tabular Environment (Grid World)"]
        E2["Low-dimensional State (CartPole)"]
        E3["Image-based (Atari)"]
    end

    subgraph "Algorithm Families"
        A1["Dynamic Programming<br>(Policy/Value Iteration)"]
        A2["Tabular RL<br>(Monte Carlo, SARSA, Q-Learning)"]
        A3["Deep Value-based<br>(DQN, DDQN, Dueling DQN)"]
        A4["Policy Gradient<br>(REINFORCE, Actor-Critic, A3C)"]
    end
    
    E1 --> A1
    E1 --> A2
    E2 --> A3
    E2 --> A4
    E3 --> A3
    E3 --> A4
```

Choose algorithms based on:

- **Environment complexity**: Start simple, then progress to more complex algorithms
- **State space**: For high-dimensional inputs like images, use deep RL methods
- **Action space**: Discrete vs. continuous actions require different algorithm types
- **Learning goals**: Exploration vs. exploitation balance

Sources: [README.md:28-55]()

## Hyperparameter Optimization

### Critical Hyperparameters

Below are recommended starting values for key hyperparameters across algorithms:

| Hyperparameter | Grid World | CartPole | Atari | Description |
|----------------|------------|----------|-------|-------------|
| Learning rate  | 0.01       | 0.001    | 0.00025 | Step size for updates |
| Discount factor (γ) | 0.9    | 0.99     | 0.99  | Weight of future rewards |
| Epsilon (ε)    | 0.1        | 1.0→0.01  | 1.0→0.1 | Exploration rate |
| Epsilon decay  | N/A        | 0.999    | Over 1M steps | Exploration schedule |
| Batch size     | N/A        | 64       | 32    | Training sample size |
| Memory size    | N/A        | 2000     | 400000 | Replay buffer capacity |
| Target update  | N/A        | Every episode | Every 10000 steps | Frequency to update target network |

Sources: [1-grid-world/4-sarsa/sarsa_agent.py:10-14](), [2-cartpole/1-dqn/cartpole_dqn.py:27-36](), [3-atari/1-breakout/breakout_dqn.py:24-36]()

### Environment-Specific Recommendations

**Grid World**
- Smaller learning rates (0.01) and discount factors (0.9) work well in this simple environment
- Constant epsilon (0.1) is usually sufficient for exploration

**CartPole**
- Higher discount factor (0.99) helps capture long-term reward signals
- Decay epsilon from 1.0 to 0.01 throughout training to balance exploration and exploitation

**Atari**
- Very slow epsilon decay over 1,000,000 steps is essential
- Use large replay buffers (400,000 transitions) to break correlations
- Implement frame skipping for efficiency (take action every 4 frames)
- Add random no-op starts to prevent memorization of action sequences:

```python
# Random no-op starts at beginning of episode
for _ in range(random.randint(1, agent.no_op_steps)):
    observe, _, _, _ = env.step(1)
```

Sources: [3-atari/1-breakout/breakout_dqn.py:195-200]()

## Neural Network Architecture Design

### Architecture Patterns

```mermaid
graph TD
    subgraph "CartPole DQN Architecture"
        CP_Input["Input(state_size=4)"] --> CP_D1["Dense(24, ReLU, he_uniform)"]
        CP_D1 --> CP_D2["Dense(24, ReLU, he_uniform)"]
        CP_D2 --> CP_Output["Dense(action_size=2, Linear)"]
    end
    
    subgraph "Atari CNN Architecture"
        A_Input["Input(84×84×4)"] --> A_C1["Conv2D(32, 8×8, stride=4, ReLU)"]
        A_C1 --> A_C2["Conv2D(64, 4×4, stride=2, ReLU)"]
        A_C2 --> A_C3["Conv2D(64, 3×3, stride=1, ReLU)"]
        A_C3 --> A_F["Flatten()"]
        A_F --> A_D["Dense(512, ReLU)"]
        A_D --> A_Output["Dense(action_size, Linear)"]
    end
    
    subgraph "Dueling DQN Architecture"
        D_Input["Input(84×84×4)"] --> D_CNN["CNN Layers (same as above)"]
        D_CNN --> D_F["Flatten()"]
        D_F --> D_Value["Value Stream: Dense(512) → Dense(1)"]
        D_F --> D_Adv["Advantage Stream: Dense(512) → Dense(actions)"]
        D_Value --> D_Combine["Combine: V(s) + A(s,a) - mean(A(s,a))"]
        D_Adv --> D_Combine
    end
```

Sources: [2-cartpole/1-dqn/cartpole_dqn.py:49-59](), [3-atari/1-breakout/breakout_dqn.py:81-91](), [3-atari/1-breakout/breakout_dueling_ddqn.py:82-103]()

### Preprocessing Techniques

**State-based environments (CartPole)**
- No explicit preprocessing in code, but consider normalizing states for stability
- Reshape states to match network input format: `state = np.reshape(state, [1, state_size])`

**Image-based environments (Atari)**
- Convert RGB to grayscale and resize to 84×84
- Stack multiple frames to capture motion (typically 4 frames)
- Convert to uint8 and normalize to [0, 1] range during prediction:

```python
def pre_processing(observe):
    processed_observe = np.uint8(
        resize(rgb2gray(observe), (84, 84), mode='constant') * 255)
    return processed_observe

# During action selection
history = np.float32(history / 255.0)
```

Sources: [3-atari/1-breakout/breakout_dqn.py:172-177](), [3-atari/1-breakout/breakout_dqn.py:98-104]()

## Training Optimization Techniques

### Agent-Environment Interaction Flow

```mermaid
sequenceDiagram
    participant Agent as Agent (DQNAgent class)
    participant Env as Environment (gym.make)
    participant Memory as Replay Memory (self.memory)
    participant Model as Q-Network (self.model)
    participant Target as Target Network (self.target_model)
    
    Agent->>Env: reset()
    Env->>Agent: initial state
    
    loop For each step in episode
        Agent->>Model: predict(state)
        Agent->>Agent: epsilon-greedy selection (get_action)
        Agent->>Env: step(action)
        Env->>Agent: next_state, reward, done
        
        Agent->>Memory: append_sample(state, action, reward, next_state, done)
        
        alt Memory size > train_start
            Agent->>Memory: Sample mini_batch
            Agent->>Target: predict(next_states)
            Agent->>Model: Update weights (train_model)
        end
        
        alt global_step % update_target_rate == 0
            Agent->>Target: update_target_model()
        end
        
        alt done == True
            Agent->>Agent: Log episode statistics
            Agent->>Agent: Save model (periodically)
            break
        end
    end
```

Sources: [2-cartpole/1-dqn/cartpole_dqn.py:114-169](), [3-atari/1-breakout/breakout_dqn.py:180-275]()

### Experience Replay Management

Effectively managing the replay memory is critical for stable learning:

1. **Memory allocation**: Use `deque` with a fixed `maxlen` to automatically remove old experiences
2. **Memory size**: Scale based on environment complexity (2000 for CartPole, 400000 for Atari)
3. **Batch sampling**: Random sampling breaks temporal correlations between consecutive experiences
4. **Pre-allocate arrays**: Allocate arrays for batch processing to improve efficiency

```python
# Efficient batch processing
update_input = np.zeros((batch_size, self.state_size))
update_target = np.zeros((batch_size, self.state_size))
```

Sources: [2-cartpole/1-dqn/cartpole_dqn.py:87-96](), [3-atari/1-breakout/breakout_dqn.py:119-131]()

### Target Network Updates

For stable learning in value-based methods:

- **Separate target network**: Creates stable Q-value targets during training
- **Update frequency**: Varies by environment complexity
  - CartPole: Update every episode
  - Atari: Update every 10,000 steps

```python
# Update target network
def update_target_model(self):
    self.target_model.set_weights(self.model.get_weights())
```

Sources: [2-cartpole/1-dqn/cartpole_dqn.py:63-64](), [3-atari/1-breakout/breakout_dqn.py:94-95]()

### Advanced Training Techniques

**Huber Loss**: More robust to outliers than MSE (used in Atari implementations)

```python
# Huber loss implementation
quadratic_part = K.clip(error, 0.0, 1.0)
linear_part = error - quadratic_part
loss = K.mean(0.5 * K.square(quadratic_part) + linear_part)
```

**Reward Clipping**: Normalize rewards to improve stability in Atari games

```python
reward = np.clip(reward, -1., 1.)
```

**Episode Terminal Handling**: Different update rule for terminal states

```python
if done[i]:
    target[i] = reward[i]  # No bootstrapping for terminal states
else:
    target[i] = reward[i] + self.discount_factor * np.amax(target_value[i])
```

Sources: [3-atari/1-breakout/breakout_dqn.py:58-76](), [3-atari/1-breakout/breakout_dqn.py:236](), [3-atari/1-breakout/breakout_dqn.py:138-142]()

## Debugging and Monitoring

### Debugging Decision Tree

```mermaid
flowchart TD
    Problem["Agent Not Learning"] --> Q1{"Does agent explore?"}
    Q1 -->|No| E1["Check Epsilon Parameters"]
    Q1 -->|Yes| Q2{"Are Q-values reasonable?"}
    
    E1 --> S1["Increase epsilon or<br>slow decay rate"]
    
    Q2 -->|No| E2["Inspect Loss<br>Function"]
    Q2 -->|Yes| Q3{"Is performance<br>improving?"}
    
    E2 --> S2a["Verify target network<br>update frequency"]
    E2 --> S2b["Check reward<br>scaling/clipping"]
    E2 --> S2c["Review learning rate"]
    
    Q3 -->|No| E3["Investigate<br>Training Stability"]
    Q3 -->|Yes| Success["Training<br>Working Correctly"]
    
    E3 --> S3a["Increase replay<br>memory size"]
    E3 --> S3b["Adjust batch size"]
    E3 --> S3c["Update target less<br>frequently"]
```

### Training Monitoring

For CartPole and Atari implementations, tracking key metrics helps diagnose issues:

- **Rewards**: Track episode total rewards to measure overall performance
- **Q-values**: Average Q-values indicate if the agent is learning value functions
- **Epsilon**: Monitor exploration rate during training
- **Loss**: Track average loss to detect instability

The Atari implementations include TensorBoard integration:

```python
# TensorBoard setup
self.summary_placeholders, self.update_ops, self.summary_op = self.setup_summary()
self.summary_writer = tf.summary.FileWriter('summary/breakout_dqn', self.sess.graph)
```

Sources: [3-atari/1-breakout/breakout_dqn.py:50-51](), [3-atari/1-breakout/breakout_dqn.py:150-171]()

### Visualization Tools

For GridWorld, visualization helps understand agent behavior:

```python
# Print Q-values for all states
env.print_value_all(agent.q_table)
```

For CartPole and Atari, enable rendering to visualize performance:

```python
# Enable rendering
self.render = True
```

Sources: [1-grid-world/4-sarsa/environment.py:74-84](), [2-cartpole/1-dqn/cartpole_dqn.py:19-20]()

## Extending the Codebase

### RL Implementation Components

```mermaid
graph TD
    subgraph "Core Components in Code"
        Agent["Agent Class<br>(e.g., DQNAgent)"] --> ENV["Environment Interface<br>(env.step, env.reset)"]
        Agent --> Model["Neural Network<br>(self.model, self.build_model)"]
        Agent --> Memory["Experience Replay<br>(self.memory)"]
        Agent --> ActionSel["Action Selection<br>(self.get_action)"]
        Agent --> Training["Training Logic<br>(self.train_model)"]
        Agent --> Target["Target Network<br>(self.target_model)"]
    end
    
    subgraph "Subcomponents"
        Model --> Architecture["Architecture Design<br>(model.add layers)"]
        Model --> Loss["Loss Function<br>(self.optimizer)"]
        Memory --> Sampling["Batch Sampling<br>(random.sample)"]
        ActionSel --> Explore["Exploration Strategy<br>(epsilon-greedy)"]
        Training --> Updates["Weight Updates<br>(model.fit or optimizer)"]
        Target --> SyncFreq["Sync Frequency<br>(update_target_rate)"]
    end
```

### Adding New Algorithms

When adding a new algorithm, follow this structure for consistency:

1. **Create agent class** with standardized methods:
   - `__init__()`: Initialize hyperparameters, build networks
   - `build_model()`: Define network architecture
   - `get_action()`: Implement action selection policy
   - `train_model()`: Update network weights
   - `update_target_model()` (if applicable): Sync target network

2. **Main training loop structure**:
   - Initialize environment and agent
   - Episode loop with state initialization
   - Step loop with action selection, environment step, memory storage
   - Periodic model saving and target updates

Sources: [2-cartpole/1-dqn/cartpole_dqn.py:17-111](), [2-cartpole/1-dqn/cartpole_dqn.py:124-169]()

### Environment Wrapper Creation

When adding a new environment, ensure it provides:

1. Standard interface: `reset()`, `step()`, `render()`
2. Appropriate state representation
3. Reward structure aligned with desired behavior
4. Terminal state detection

For Grid World environments, visualization helps debugging:

```python
def print_value_all(self, q_table):
    # Visualize Q-values for all states
    # Implementation that renders Q-values on the grid
```

Sources: [1-grid-world/4-sarsa/environment.py:74-84]()

## Common Pitfalls and Solutions

### Exploration vs. Exploitation

**Pitfall**: Agent gets stuck in local optima or fails to explore effectively
**Solution**:
- Start with high epsilon (1.0) with appropriate decay schedule
- For Atari, use a very slow decay over 1,000,000 steps
- Implement random actions at start of episodes (no-op steps)

### Training Instability

**Pitfall**: Q-values diverge or oscillate during training
**Solution**:
- Use target networks and update them less frequently
- Clip rewards and gradients to prevent large updates
- Use Huber loss instead of MSE for robustness
- Ensure sufficient replay buffer size (larger for complex environments)

### Memory Management

**Pitfall**: Excessive memory consumption, especially for Atari games
**Solution**:
- Store preprocessed frames as uint8 (not float32)
- Preprocess images to 84×84 grayscale
- Release memory explicitly when not needed
- Adjust replay buffer size based on available RAM

### Reward Design

**Pitfall**: Sparse or poorly structured rewards make learning difficult
**Solution**:
- For CartPole, penalize termination: `reward = reward if not done or score == 499 else -100`
- For Atari, clip rewards: `reward = np.clip(reward, -1., 1.)`
- Consider reward shaping for complex tasks (while preserving optimal policy)

Sources: [2-cartpole/1-dqn/cartpole_dqn.py:140](), [3-atari/1-breakout/breakout_dqn.py:236]()

### Dead ReLU Problem

**Pitfall**: ReLU neurons can "die" during training
**Solution**:
- Use proper weight initialization (he_uniform for ReLU)
- Consider LeakyReLU for advanced implementations
- Monitor activation patterns during training

```python
model.add(Dense(24, input_dim=self.state_size, activation='relu',
                kernel_initializer='he_uniform'))
```

Sources: [2-cartpole/1-dqn/cartpole_dqn.py:52-53]()

### Debugging Final Checklist

If your implementation isn't learning:

1. Verify exploration is working (check action distribution)
2. Confirm reward signals are meaningful and properly scaled
3. Check target network update frequency (less frequent for stability)
4. Ensure batch size is appropriate (larger batches are more stable)
5. Verify neural network architecture complexity matches the problem
6. Monitor loss values for instability or explosion
7. Review preprocessing steps for image-based environments

Sources: [README.md:9-10](), [3-atari/1-breakout/breakout_dqn.py:242-269]()