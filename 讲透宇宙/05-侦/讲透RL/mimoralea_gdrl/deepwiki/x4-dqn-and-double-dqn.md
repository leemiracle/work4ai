<!-- source: DeepWiki mcp.deepwiki.com · repo mimoralea/gdrl · extra page DQN and Double DQN · fetched 2026-11-13 -->

# DQN and Double DQN

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/chapter_08/chapter-08.ipynb](notebooks/chapter_08/chapter-08.ipynb)
- [notebooks/chapter_09/chapter-09.ipynb](notebooks/chapter_09/chapter-09.ipynb)
- [notebooks/chapter_10/chapter-10.ipynb](notebooks/chapter_10/chapter-10.ipynb)

</details>



## Purpose and Scope

This document explains the implementation of DQN (Deep Q-Network) and Double DQN algorithms, which are foundational value-based deep reinforcement learning methods. These algorithms extend classical Q-learning by using neural networks to approximate Q-values, enabling learning in high-dimensional state spaces.

**Related Pages:**
- For the neural network architectures used, see [Neural Network Architectures](#4.1.1)
- For Dueling DQN architecture and Prioritized Experience Replay, see [Dueling DQN and Prioritized Experience Replay](#4.1.3)
- For exploration strategies, see [Action Selection Strategies](#4.1.4)
- For replay buffer implementation, see [Replay Buffer Implementation](#4.1.5)

**Sources:** notebooks/chapter_09/chapter-09.ipynb:1-10, README.md:30-134

---

## Algorithm Overview

### DQN (Deep Q-Network)

DQN introduced three key innovations to stabilize deep reinforcement learning:

1. **Experience Replay**: Stores transitions in a replay buffer and samples random mini-batches for training, breaking temporal correlations
2. **Target Network**: Maintains a separate network for computing target Q-values, updated periodically to stabilize learning
3. **Neural Network Approximation**: Uses deep neural networks (FCQ) to approximate Q-values for high-dimensional state spaces

### Double DQN (DDQN)

Double DQN addresses the overestimation bias inherent in DQN by decoupling action selection from action evaluation:
- **Online network** selects the best action for the next state
- **Target network** evaluates the Q-value of that selected action

This prevents the maximization bias that occurs when the same network both selects and evaluates actions.

**Sources:** notebooks/chapter_09/chapter-09.ipynb:1-10, notebooks/chapter_10/chapter-10.ipynb:1-10

---

## DQN Components and Architecture

```mermaid
graph TB
    subgraph "DQN Agent"
        OnlineNet["Online Network<br/>(FCQ)"]
        TargetNet["Target Network<br/>(FCQ)"]
        ReplayBuf["ReplayBuffer<br/>store/sample"]
        Strategy["Training Strategy<br/>(EGreedyStrategy)"]
    end
    
    subgraph "Environment Interaction"
        Env["Gym Environment"]
        State["Current State"]
        Action["Action"]
        Reward["Reward"]
        NextState["Next State"]
    end
    
    subgraph "Training Loop"
        InteractionStep["interaction_step()"]
        OptimizeModel["optimize_model()"]
        UpdateNetwork["update_network()"]
    end
    
    Strategy -->|"select_action()"| OnlineNet
    OnlineNet -->|"Q-values"| Action
    Action --> Env
    Env --> Reward
    Env --> NextState
    
    InteractionStep -->|"store experience"| ReplayBuf
    ReplayBuf -->|"sample batch"| OptimizeModel
    OptimizeModel -->|"forward pass"| OnlineNet
    OptimizeModel -->|"target Q-values"| TargetNet
    OptimizeModel -->|"backprop + optimize"| OnlineNet
    
    UpdateNetwork -->|"soft update:<br/>tau * online +<br/>(1-tau) * target"| TargetNet
```

**Sources:** notebooks/chapter_10/chapter-10.ipynb:615-865

---

## FCQ Network Architecture

The `FCQ` (Fully Connected Q-network) class implements the neural network that approximates Q-values:

| Component | Description |
|-----------|-------------|
| **Input Layer** | `nn.Linear(input_dim, hidden_dims[0])` - Maps state to first hidden layer |
| **Hidden Layers** | Configurable depth with activation function (default: `F.relu`) |
| **Output Layer** | `nn.Linear(hidden_dims[-1], output_dim)` - Outputs Q-value for each action |
| **Device Management** | Automatically moves to GPU if available (`cuda:0`) |
| **Input Formatting** | `_format()` method converts numpy arrays to torch tensors |

### Key Methods

```mermaid
graph LR
    Input["State<br/>(numpy/tensor)"]
    Format["_format()<br/>Convert to tensor"]
    Forward["forward()<br/>Pass through network"]
    Output["Q-values<br/>(one per action)"]
    
    Input --> Format
    Format --> Forward
    Forward --> Output
```

The `forward()` method implements the forward pass:
1. Format input state as tensor
2. Apply activation to input layer
3. Pass through hidden layers with activation
4. Output layer produces Q-values (no activation)

**Sources:** notebooks/chapter_09/chapter-09.ipynb:282-334

---

## Double DQN Update Rule

### Standard DQN Update

In standard DQN, the target Q-value is computed as:

```
target_q = reward + gamma * max(target_network(next_state))
```

This can lead to **overestimation bias** because the same network selects and evaluates actions.

### Double DQN Update

```mermaid
graph TB
    NextState["Next State s'"]
    
    subgraph "Action Selection"
        OnlineNet["Online Network"]
        SelectAction["argmax_a Q_online(s', a)"]
    end
    
    subgraph "Action Evaluation"
        TargetNet["Target Network"]
        EvalAction["Q_target(s', a_selected)"]
    end
    
    TargetQ["Target Q-value:<br/>r + γ * Q_target(s', a_selected)"]
    Loss["TD Error & Loss:<br/>(Q_online(s,a) - target)²"]
    
    NextState --> OnlineNet
    OnlineNet --> SelectAction
    SelectAction -->|"Best action index"| EvalAction
    NextState --> TargetNet
    TargetNet --> EvalAction
    EvalAction --> TargetQ
    TargetQ --> Loss
```

### Implementation in `optimize_model`

The Double DQN logic is implemented as follows:

```python
# 1. Use online network to SELECT best action
argmax_a_q_sp = self.online_model(next_states).max(1)[1]

# 2. Use target network to EVALUATE that action
q_sp = self.target_model(next_states).detach()
max_a_q_sp = q_sp[np.arange(batch_size), argmax_a_q_sp].unsqueeze(1)

# 3. Compute target Q-value
target_q_sa = rewards + (self.gamma * max_a_q_sp * (1 - is_terminals))

# 4. Compute current Q-value prediction
q_sa = self.online_model(states).gather(1, actions)

# 5. Compute TD error and loss
td_error = q_sa - target_q_sa
value_loss = td_error.pow(2).mul(0.5).mean()
```

**Sources:** notebooks/chapter_10/chapter-10.ipynb:638-655

---

## Training Loop Flow

```mermaid
graph TD
    Init["Initialize:<br/>- online_model (FCQ)<br/>- target_model (FCQ)<br/>- replay_buffer<br/>- optimizer"]
    
    EpisodeStart["Start Episode:<br/>state = env.reset()"]
    
    InteractionStep["interaction_step():<br/>1. select_action()<br/>2. env.step()<br/>3. store experience"]
    
    CheckBuffer{"len(buffer) ><br/>min_samples?"}
    
    Sample["Sample batch<br/>from replay_buffer"]
    
    Optimize["optimize_model():<br/>1. Compute Double DQN targets<br/>2. Compute loss<br/>3. Backprop & update"]
    
    CheckUpdate{"Total steps %<br/>update_freq == 0?"}
    
    UpdateTarget["update_network():<br/>Soft update target network"]
    
    CheckTerminal{"Terminal?"}
    
    Evaluate["evaluate():<br/>Test performance"]
    
    CheckGoal{"Reached<br/>goal?"}
    
    End["Training Complete"]
    
    Init --> EpisodeStart
    EpisodeStart --> InteractionStep
    InteractionStep --> CheckBuffer
    
    CheckBuffer -->|No| CheckUpdate
    CheckBuffer -->|Yes| Sample
    Sample --> Optimize
    Optimize --> CheckUpdate
    
    CheckUpdate -->|Yes| UpdateTarget
    CheckUpdate -->|No| CheckTerminal
    UpdateTarget --> CheckTerminal
    
    CheckTerminal -->|No| InteractionStep
    CheckTerminal -->|Yes| Evaluate
    
    Evaluate --> CheckGoal
    CheckGoal -->|No| EpisodeStart
    CheckGoal -->|Yes| End
```

**Sources:** notebooks/chapter_10/chapter-10.ipynb:678-797

---

## Interaction Step

The `interaction_step()` method handles environment interaction during training:

| Step | Action | Code Reference |
|------|--------|----------------|
| 1 | Select action using training strategy | `training_strategy.select_action(online_model, state)` |
| 2 | Execute action in environment | `env.step(action)` |
| 3 | Determine if failure (not truncation) | Check `TimeLimit.truncated` in info |
| 4 | Store experience in replay buffer | `replay_buffer.store((s, a, r, s', done))` |
| 5 | Update episode statistics | Accumulate reward, timesteps, exploration count |

```python
def interaction_step(self, state, env):
    action = self.training_strategy.select_action(self.online_model, state)
    new_state, reward, is_terminal, info = env.step(action)
    
    # Distinguish true failure from time limit truncation
    is_truncated = 'TimeLimit.truncated' in info and info['TimeLimit.truncated']
    is_failure = is_terminal and not is_truncated
    
    experience = (state, action, reward, new_state, float(is_failure))
    self.replay_buffer.store(experience)
    
    # Update statistics
    self.episode_reward[-1] += reward
    self.episode_timestep[-1] += 1
    self.episode_exploration[-1] += int(self.training_strategy.exploratory_action_taken)
    
    return new_state, is_terminal
```

**Sources:** notebooks/chapter_10/chapter-10.ipynb:657-667

---

## Target Network Updates

DQN uses **soft updates** to gradually sync the target network with the online network:

```python
def update_network(self, tau=None):
    tau = self.tau if tau is None else tau
    for target, online in zip(self.target_model.parameters(), 
                              self.online_model.parameters()):
        target_ratio = (1.0 - tau) * target.data
        online_ratio = tau * online.data
        mixed_weights = target_ratio + online_ratio
        target.data.copy_(mixed_weights)
```

| Parameter | Typical Value | Description |
|-----------|---------------|-------------|
| `tau` | 0.001 - 0.01 | Soft update coefficient |
| `update_target_every_steps` | 100 - 1000 | Frequency of target updates |

**Update formula:** `θ_target ← (1 - τ) * θ_target + τ * θ_online`

- When `tau = 1.0`: Hard update (complete copy)
- When `tau = 0.001`: Very gradual update (99.9% old, 0.1% new)

**Sources:** notebooks/chapter_10/chapter-10.ipynb:669-676

---

## Key Hyperparameters

| Hyperparameter | Purpose | Typical Range |
|----------------|---------|---------------|
| `n_warmup_batches` | Number of batches to fill replay buffer before training | 10 - 100 |
| `update_target_every_steps` | Frequency of target network updates | 100 - 1000 steps |
| `tau` | Soft update coefficient for target network | 0.001 - 0.01 |
| `max_gradient_norm` | Gradient clipping threshold | 1.0 - 10.0 |
| `gamma` | Discount factor | 0.95 - 0.999 |
| `batch_size` | Mini-batch size for training | 32 - 128 |
| `replay_buffer_size` | Maximum number of transitions stored | 10,000 - 1,000,000 |

**Sources:** notebooks/chapter_10/chapter-10.ipynb:615-637

---

## DQN vs Double DQN Comparison

```mermaid
graph TB
    subgraph "DQN (Single Network for Both)"
        DQN_Next["Next State s'"]
        DQN_Target["Target Network"]
        DQN_Max["max_a Q_target(s', a)"]
        DQN_Result["May overestimate:<br/>Same network selects<br/>and evaluates"]
        
        DQN_Next --> DQN_Target
        DQN_Target --> DQN_Max
        DQN_Max --> DQN_Result
    end
    
    subgraph "Double DQN (Decoupled Selection & Evaluation)"
        DDQN_Next["Next State s'"]
        DDQN_Online["Online Network"]
        DDQN_Target["Target Network"]
        DDQN_Select["Select: argmax_a Q_online(s', a)"]
        DDQN_Eval["Evaluate: Q_target(s', a_selected)"]
        DDQN_Result["Reduced overestimation:<br/>Different networks for<br/>selection vs evaluation"]
        
        DDQN_Next --> DDQN_Online
        DDQN_Next --> DDQN_Target
        DDQN_Online --> DDQN_Select
        DDQN_Select --> DDQN_Eval
        DDQN_Target --> DDQN_Eval
        DDQN_Eval --> DDQN_Result
    end
```

### Performance Impact

Double DQN typically:
- **Reduces overestimation bias** in Q-value estimates
- **Improves stability** during training
- **Achieves better final performance** on many benchmarks
- **Requires minimal additional computation** (just an extra forward pass)

**Sources:** notebooks/chapter_10/chapter-10.ipynb:638-655

---

## Training Statistics Tracking

The training loop tracks comprehensive metrics:

```mermaid
graph LR
    subgraph "Per-Episode Metrics"
        EpReward["episode_reward<br/>(cumulative reward)"]
        EpTimestep["episode_timestep<br/>(steps taken)"]
        EpExplore["episode_exploration<br/>(exploratory actions)"]
        EpSeconds["episode_seconds<br/>(wall-clock time)"]
    end
    
    subgraph "Evaluation"
        EvalScore["evaluation_scores<br/>(greedy performance)"]
    end
    
    subgraph "Aggregated Statistics"
        Mean10["mean_10_reward"]
        Mean100["mean_100_reward"]
        Mean100Eval["mean_100_eval_score"]
        ExploreRatio["mean_100_exp_rat"]
    end
    
    EpReward --> Mean10
    EpReward --> Mean100
    EvalScore --> Mean100Eval
    EpExplore --> ExploreRatio
    EpTimestep --> ExploreRatio
```

These statistics are used for:
- **Progress monitoring**: Console output every N seconds
- **Convergence detection**: Check if `mean_100_eval_score >= goal_mean_100_reward`
- **Debugging**: Track exploration ratio decay over time
- **Analysis**: Saved to `.npy` files for post-training analysis

**Sources:** notebooks/chapter_10/chapter-10.ipynb:692-797

---

## Model Checkpointing and Evaluation

### Checkpoint Management

The `save_checkpoint()` method saves model state after each episode:

```python
def save_checkpoint(self, episode_idx, model):
    torch.save(model.state_dict(), 
               os.path.join(self.checkpoint_dir, 'model.{}.tar'.format(episode_idx)))
```

The `get_cleaned_checkpoints()` method retains only key checkpoints:
- Linearly samples `n_checkpoints` (default: 5) from training progression
- Deletes intermediate checkpoints to save disk space

### Evaluation

The `evaluate()` method tests the learned policy without exploration:
- Uses `evaluation_strategy` (typically `GreedyStrategy`)
- Runs for `n_episodes` (default: 1 during training, 100 for final evaluation)
- Returns mean and standard deviation of episode returns

**Sources:** notebooks/chapter_10/chapter-10.ipynb:799-829, 862-865

---

## Usage Example Pattern

The typical workflow for using DQN/DDQN:

1. **Define environment factory**
   ```python
   make_env_fn, make_env_kargs = get_make_env_fn(...)
   ```

2. **Configure agent**
   ```python
   agent = DuelingDDQN(
       replay_buffer_fn=lambda: ReplayBuffer(max_size=100000, batch_size=64),
       value_model_fn=lambda nS, nA: FCQ(nS, nA, hidden_dims=(512, 256)),
       value_optimizer_fn=lambda model, lr: optim.Adam(model.parameters(), lr=lr),
       value_optimizer_lr=0.0001,
       max_gradient_norm=float('inf'),
       training_strategy_fn=lambda: EGreedyExpStrategy(...),
       evaluation_strategy_fn=lambda: GreedyStrategy(),
       n_warmup_batches=5,
       update_target_every_steps=10,
       tau=0.001
   )
   ```

3. **Train**
   ```python
   result, final_score, training_time, wallclock_time = agent.train(
       make_env_fn=make_env_fn,
       make_env_kargs=make_env_kargs,
       seed=42,
       gamma=0.99,
       max_minutes=60,
       max_episodes=1000,
       goal_mean_100_reward=475
   )
   ```

4. **Visualize**
   ```python
   agent.demo_last()          # Show final policy
   agent.demo_progression()   # Show learning progression
   ```

**Sources:** notebooks/chapter_10/chapter-10.ipynb:615-865

---

## Key Differences from Standard Q-Learning

| Aspect | Tabular Q-Learning | DQN/Double DQN |
|--------|-------------------|-----------------|
| **State Representation** | Discrete state table | Neural network approximation |
| **Experience Usage** | Single-step updates | Batch updates from replay buffer |
| **Target Stability** | Direct Q-value updates | Separate target network |
| **Overestimation** | Present in both | DDQN addresses via decoupling |
| **Scalability** | Limited to small state spaces | Handles high-dimensional states |
| **Update Rule** | Q(s,a) ← Q(s,a) + α[...] | Gradient descent on MSE loss |

**Sources:** notebooks/chapter_09/chapter-09.ipynb:1-10, notebooks/chapter_10/chapter-10.ipynb:638-655

---

