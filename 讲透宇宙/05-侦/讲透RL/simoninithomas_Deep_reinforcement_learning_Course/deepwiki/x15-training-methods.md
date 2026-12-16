<!-- source: DeepWiki mcp.deepwiki.com · repo simoninithomas/Deep_reinforcement_learning_Course · extra page Training Methods · fetched 2026-12-07 -->

# Training Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb](A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb)
- [A2C with Sonic the Hedgehog/agent.py](A2C with Sonic the Hedgehog/agent.py)
- [A2C with Sonic the Hedgehog/architecture.py](A2C with Sonic the Hedgehog/architecture.py)
- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb](Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb)
- [Policy Gradients/Cartpole/assets/catpole.png](Policy Gradients/Cartpole/assets/catpole.png)
- [Policy Gradients/Cartpole/models/checkpoint](Policy Gradients/Cartpole/models/checkpoint)
- [Policy Gradients/Cartpole/models/model.ckpt.data-00000-of-00001](Policy Gradients/Cartpole/models/model.ckpt.data-00000-of-00001)
- [Policy Gradients/Cartpole/models/model.ckpt.index](Policy Gradients/Cartpole/models/model.ckpt.index)
- [Policy Gradients/Cartpole/models/model.ckpt.meta](Policy Gradients/Cartpole/models/model.ckpt.meta)

</details>



This page documents the training methodologies used across different reinforcement learning algorithms in the Deep Reinforcement Learning Course repository. It covers common training patterns, reward processing techniques, optimization approaches, and monitoring methods that are implemented in various algorithms such as REINFORCE, A2C, and PPO. For details about neural network architectures used in these implementations, see [Neural Network Architectures](#6.1).

## Common Training Patterns

The repository implements two primary training paradigms: episode-based training (used in REINFORCE) and step-based training with parallel environments (used in A2C/PPO).

```mermaid
graph TD
    subgraph "Episode-based Training (REINFORCE)"
        E1["Initialize Policy"] --> E2["For each episode"]
        E2 --> E3["Reset environment"]
        E3 --> E4["Collect episode data<br/>(states, actions, rewards)"]
        E4 --> E5["Episode complete?"]
        E5 -->|"No"| E4
        E5 -->|"Yes"| E6["Process rewards<br/>(discount, normalize)"]
        E6 --> E7["Update policy"]
        E7 --> E2
    end
    
    subgraph "Step-based Training (A2C/PPO)"
        S1["Initialize Policy"] --> S2["Initialize Runner"]
        S2 --> S3["Collect batch of experiences<br/>across multiple environments"]
        S3 --> S4["Calculate advantages"]
        S4 --> S5["Update policy"]
        S5 --> S6["Batch complete?"]
        S6 -->|"No"| S3
        S6 -->|"Yes"| S7["Done?"]
        S7 -->|"No"| S3
        S7 -->|"Yes"| S8["End training"]
    end
```

Sources: [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:282-301](), [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb:220-239]()

### Episode-based Training (REINFORCE)

In the REINFORCE implementation, training proceeds one complete episode at a time:

1. Initialize the policy network
2. For each episode:
   - Reset the environment
   - Collect states, actions, and rewards until episode completion
   - Process rewards (apply discounting and normalization)
   - Update the policy using calculated rewards
   - Repeat until convergence or maximum episodes reached

The pseudocode from the Cartpole implementation illustrates this approach:

```
Create the NN
maxReward = 0 # Keep track of maximum reward
For episode in range(max_episodes):
    episode + 1
    reset environment
    reset stores (states, actions, rewards)
    
    For each step:
        Choose action a
        Perform action a
        Store s, a, r
        If done:
            Calculate sum reward
            Calculate gamma Gt
            Optimize
```

Sources: [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:282-301]()

### Step-based Training (A2C/PPO)

For more advanced algorithms like A2C and PPO, training uses multiple parallel environments and proceeds in fixed-length steps rather than full episodes:

1. Initialize policy and value networks
2. Initialize a runner to collect experiences
3. Training loop:
   - Run multiple environments to collect a batch of experiences
   - Calculate advantages for the collected transitions
   - Update policy and value networks
   - Repeat until total timesteps reached

As described in the A2C notebook:

```
The learn function can be seen as the gathering of all the logic of our A2C
- Instantiate the model object (that creates step_model and train_model)
- Instantiate the runner object
- Train always in two phases:
    - Run to get a batch of experiences
    - Train that batch of experiences
```

Sources: [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb:220-239](), [A2C with Sonic the Hedgehog/agent.py:25-36]()

## Reward Processing

Proper reward processing is crucial for effective reinforcement learning. The repository implements several techniques:

```mermaid
graph LR
    R1["Raw rewards"] --> D["Discounting"]
    D --> N["Normalization"]
    N --> A["Advantage<br/>Estimation"]
    A --> L["Loss<br/>Calculation"]
```

### Reward Discounting

All implementations use temporal discounting to prioritize immediate rewards over future ones:

```python
def discount_and_normalize_rewards(episode_rewards):
    discounted_episode_rewards = np.zeros_like(episode_rewards)
    cumulative = 0.0
    for i in reversed(range(len(episode_rewards))):
        cumulative = cumulative * gamma + episode_rewards[i]
        discounted_episode_rewards[i] = cumulative
```

The discount factor (gamma) varies by implementation:
- REINFORCE: γ = 0.95
- A2C: γ = 0.99

Sources: [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:167-178]()

### Reward Normalization

After discounting, rewards are normalized to have zero mean and unit variance to stabilize training:

```python
mean = np.mean(discounted_episode_rewards)
std = np.std(discounted_episode_rewards)
discounted_episode_rewards = (discounted_episode_rewards - mean) / (std)
```

Sources: [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:173-176]()

### Advantage Estimation

More advanced algorithms use advantage estimation to determine how much better an action is compared to the average action:

1. **A2C uses Generalized Advantage Estimation (GAE)**:
   - Balances bias and variance in advantage estimates
   - Controlled by λ parameter (typically 0.95)
   - Calculated as: A(s,a) = Σ(γλ)^i · δ_t+i where δ_t = r_t + γV(s_{t+1}) - V(s_t)

2. **REINFORCE** uses the full return as advantage (equivalent to λ=1)

Sources: [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb:213-214]()

## Optimization Techniques

The repository implements various optimization techniques across algorithms:

### Loss Functions

Different algorithms use different loss functions:

```mermaid
graph TD
    subgraph "Loss Functions"
        L1["REINFORCE: -log(π(a|s)) * R"]
        L2["A2C: -log(π(a|s)) * A + vf_coef * (R - V(s))² - ent_coef * H(π)"]
    end
```

1. **REINFORCE** uses a simple policy gradient loss:
   ```python
   neg_log_prob = tf.nn.softmax_cross_entropy_with_logits_v2(logits = fc3, labels = actions)
   loss = tf.reduce_mean(neg_log_prob * discounted_episode_rewards_)
   ```

2. **A2C** uses a more complex loss with policy, value, and entropy terms:
   - Policy loss: -log(π(a|s)) * A
   - Value loss: vf_coef * (R - V(s))²
   - Entropy bonus: -ent_coef * H(π)

Sources: [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:236-241](), [A2C with Sonic the Hedgehog/agent.py:30-32]()

### Optimizers and Hyperparameters

All implementations use Adam optimizer with varying learning rates:

| Hyperparameter | REINFORCE | A2C |
|----------------|-----------|-----|
| Learning Rate | 0.01 | 2e-4 |
| Discount Factor (γ) | 0.95 | 0.99 |
| GAE Lambda (λ) | N/A | 0.95 |
| Value Function Coefficient | N/A | 0.5 |
| Entropy Coefficient | N/A | 0.01 |
| Gradient Clipping | None | 0.5 |
| Batch Size | Episode length | 2048 steps |
| Total Timesteps | 300 episodes | 10M steps |

REINFORCE optimizer definition:
```python
train_opt = tf.train.AdamOptimizer(learning_rate).minimize(loss)
```

A2C hyperparameters:
```python
model.learn(
    nsteps=2048,  # Steps per environment
    total_timesteps=10000000,
    gamma=0.99,
    lam=0.95,
    vf_coef=0.5,
    ent_coef=0.01,
    lr=2e-4,
    max_grad_norm=0.5
)
```

Sources: [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:244](), [A2C with Sonic the Hedgehog/agent.py:27-35]()

### Regularization Techniques

Two primary regularization techniques are used:

1. **Entropy Bonus**:
   - Encourages exploration by penalizing certainty in action distributions
   - Controlled by `ent_coef` (0.01 in A2C)

2. **Gradient Clipping**:
   - Prevents large policy updates that could destabilize training
   - Controlled by `max_grad_norm` (0.5 in A2C)

Sources: [A2C with Sonic the Hedgehog/agent.py:32-34]()

## A2C Runner Implementation

The A2C/PPO implementations use a "Runner" to collect experiences from multiple environments simultaneously:

```mermaid
graph TD
    subgraph "Runner"
        R1["Multiple environments<br/>running in parallel"] --> R2["step_model selects actions"]
        R2 --> R3["Take actions in environments"]
        R3 --> R4["Collect observations, rewards, dones"]
        R4 --> R5["Calculate advantages"]
        R5 --> R6["Return batch of experiences"]
    end
```

The Runner workflow:
1. Each environment sends 1 timestep (4 stacked frames as observation)
2. The `step_model` processes observations and returns actions and value estimates
3. Runner stores observations, actions, values, and done flags
4. Actions are taken in environments and consequences observed
5. Advantages are calculated using Generalized Advantage Estimation

Sources: [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb:205-213]()

## Monitoring and Evaluation

The implementations include various techniques to monitor training progress:

### TensorBoard Integration

REINFORCE implementation tracks:
- Loss values
- Mean reward

```python
writer = tf.summary.FileWriter("/tensorboard/pg/1")
tf.summary.scalar("Loss", loss)
tf.summary.scalar("Reward_mean", mean_reward_)
write_op = tf.summary.merge_all()
```

Sources: [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:263-271]()

### Explained Variance

A2C tracks "explained variance" as a key metric for value function quality:

`ev = 1 - Variance[y - ypredicted] / Variance[y]`

This metric indicates how well the value function predicts returns:
- ev = 0: Might as well have predicted zero
- ev < 0: Worse than predicting zero (overfitting)
- ev = 1: Perfect prediction

The goal is for explained variance to approach 1 during training.

Sources: [A2C with Sonic the Hedgehog/How works Sonic A2C.ipynb:230-238]()

### Model Saving

Both implementations save models when performance improves:

REINFORCE:
```python
if total_rewards > maximumRewardRecorded:
    maximumRewardRecorded = total_rewards
    saver.save(sess, "./models/model.ckpt")
    print("Model saved")
```

Sources: [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:456-460]()

## Training Environment Parallelism

A key difference between implementations is the level of environment parallelism:

```mermaid
graph TD
    subgraph "Single Environment (REINFORCE)"
        SE1["Policy Network"] --> SE2["Single Environment"]
        SE2 --> SE3["Sequential Episodes"]
    end
    
    subgraph "Multiple Environments (A2C/PPO)"
        ME1["Policy Network"] --> ME2["Environment 1"]
        ME1 --> ME3["Environment 2"]
        ME1 --> ME4["..."]
        ME1 --> ME5["Environment N"]
        ME2 --> ME6["Parallel Experience Collection"]
        ME3 --> ME6
        ME4 --> ME6
        ME5 --> ME6
    end
```

A2C uses `SubprocVecEnv` to run multiple environments in parallel processes:

```python
model.learn(
    policy=policies.A2CPolicy,
    env=SubprocVecEnv([env.make_train_0, env.make_train_1, ..., env.make_train_12]),
    ...
)
```

This parallelism provides several benefits:
1. Faster data collection
2. More diverse experiences
3. Reduced correlation between samples in a batch
4. More stable gradient estimates

Sources: [A2C with Sonic the Hedgehog/agent.py:25-26]()