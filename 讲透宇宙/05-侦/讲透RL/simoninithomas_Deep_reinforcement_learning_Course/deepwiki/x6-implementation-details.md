<!-- source: DeepWiki mcp.deepwiki.com · repo simoninithomas/Deep_reinforcement_learning_Course · extra page Implementation Details · fetched 2026-12-07 -->

# Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PPO with Sonic the Hedgehog/assets/PPO.png](PPO with Sonic the Hedgehog/assets/PPO.png)
- [PPO with Sonic the Hedgehog/model.py](PPO with Sonic the Hedgehog/model.py)
- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb](Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb)
- [Policy Gradients/Cartpole/assets/catpole.png](Policy Gradients/Cartpole/assets/catpole.png)
- [Policy Gradients/Cartpole/models/checkpoint](Policy Gradients/Cartpole/models/checkpoint)
- [Policy Gradients/Cartpole/models/model.ckpt.data-00000-of-00001](Policy Gradients/Cartpole/models/model.ckpt.data-00000-of-00001)
- [Policy Gradients/Cartpole/models/model.ckpt.index](Policy Gradients/Cartpole/models/model.ckpt.index)
- [Policy Gradients/Cartpole/models/model.ckpt.meta](Policy Gradients/Cartpole/models/model.ckpt.meta)

</details>



This page provides a comprehensive overview of the cross-cutting implementation details shared across different reinforcement learning algorithms in the Deep Reinforcement Learning Course repository. It covers the common architectural patterns, preprocessing techniques, and training methods used throughout the codebase. For algorithm-specific implementations, see [Policy Gradient Methods](#2) and [Value-Based Methods](#3).

## Common Preprocessing Techniques

All implementations in this repository share similar preprocessing steps to handle environment observations and rewards:

### Reward Processing

One of the most fundamental preprocessing steps in reinforcement learning is the discounting and normalization of rewards:

```python
def discount_and_normalize_rewards(episode_rewards):
    discounted_episode_rewards = np.zeros_like(episode_rewards)
    cumulative = 0.0
    for i in reversed(range(len(episode_rewards))):
        cumulative = cumulative * gamma + episode_rewards[i]
        discounted_episode_rewards[i] = cumulative
    
    mean = np.mean(discounted_episode_rewards)
    std = np.std(discounted_episode_rewards)
    discounted_episode_rewards = (discounted_episode_rewards - mean) / (std + 1e-8)
    
    return discounted_episode_rewards
```

This function performs two key operations:
1. **Discounting** - Applies the discount factor gamma to calculate the cumulative future reward
2. **Normalization** - Normalizes the rewards to have zero mean and unit variance for stable training

Sources: [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:167-178]()

For advanced algorithms like PPO, a more sophisticated approach called Generalized Advantage Estimation (GAE) is used:

```mermaid
flowchart TD
    subgraph "Advantage Estimation"
        R["Rewards"] --> |"Calculate delta"| D["Delta = r + gamma * V(s') - V(s)"]
        D --> |"Apply GAE"| A["Advantage = delta + gamma * lambda * nextnonterminal * lastgaelam"]
        A --> |"Returns = Advantages + Values"| RET["Returns"]
    end
```

Sources: [PPO with Sonic the Hedgehog/model.py:265-301]()

### Frame Processing

For visual environments like Sonic and Doom, the implementations apply several frame processing techniques:

```mermaid
flowchart LR
    subgraph "Frame Processing Pipeline"
        RI["Raw Image"] --> CR["Crop"]
        CR --> RS["Resize"]
        RS --> GS["Grayscale"]
        GS --> NM["Normalize"]
        NM --> SK["Frame Stacking"]
        SK --> PI["Processed Input"]
    end
```

Frame stacking is particularly important for handling environments with temporal dependencies, where a single frame doesn't provide enough information about motion or velocity.

## Neural Network Architectures

The repository implements different neural network architectures depending on the algorithm and environment. However, there are common patterns across implementations.

### Policy Network Architectures

```mermaid
flowchart LR
    subgraph "Policy Network Architecture"
        IN["Input State"] --> FC1["Fully Connected / CNN Layers"]
        FC1 --> FC2["Hidden Layers"]
        FC2 --> OUT["Policy Output (Softmax)"]
        
        subgraph "Value Network (Actor-Critic Methods)"
            FC2 --> VL["Value Output"]
        end
    end
```

#### Simple Policy Networks (REINFORCE)

In the Cartpole REINFORCE implementation, a simple 3-layer fully connected network is used:

```mermaid
flowchart LR
    subgraph "REINFORCE Network (Cartpole)"
        I["Input (4)"] --> |"fully_connected"| FC1["FC Layer (10)"]
        FC1 --> |"ReLU"| FC2["FC Layer (2)"]
        FC2 --> |"ReLU"| FC3["FC Layer (2)"]
        FC3 --> |"Softmax"| OUT["Action Probabilities"]
    end
```

Sources: [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:214-233]()

#### Advanced Policy Networks (PPO/A2C)

For more complex environments like Sonic that use pixel inputs, convolutional networks are employed:

```mermaid
flowchart LR
    subgraph "PPO Network (Sonic)"
        I["Input State"] --> |"Convolution Layers"| CNN["Feature Maps"]
        CNN --> |"Flatten"| FL["Flattened Features"]
        FL --> |"Fully Connected"| FC["Hidden Layer"]
        FC --> |"Policy Head"| P["Policy Output"]
        FC --> |"Value Head"| V["Value Output"]
    end
```

In the PPO implementation, the network architecture serves dual purposes:
1. **Policy Network** - Outputs action probabilities
2. **Value Network** - Estimates the state value function

Sources: [PPO with Sonic the Hedgehog/model.py:66-74]()

## Training Methods

### Experience Collection

A common pattern across implementations is the way experiences are collected from the environment:

```mermaid
flowchart TD
    subgraph "Runner Class Experience Collection"
        ENV["Environment"] --> |"Step"| OBS["Observations"]
        OBS --> |"Forward Pass"| ACT["Actions"]
        ACT --> |"Execute in Env"| REW["Rewards"]
        REW --> |"Store in Buffer"| BUF["Experience Buffer"]
        BUF --> |"Process"| BATCH["Training Batch"]
    end
```

In the PPO implementation, a `Runner` class manages experience collection:

Sources: [PPO with Sonic the Hedgehog/model.py:202-303]()

### Policy Optimization Techniques

The repository implements various policy optimization approaches:

1. **REINFORCE** - Uses Monte Carlo returns and the log probability of actions
2. **PPO** - Employs clipping to constrain policy updates

The PPO clipping mechanism is particularly important:

```mermaid
flowchart LR
    subgraph "PPO Clipping Mechanism"
        R["Ratio = pi_new/pi_old"] --> |"Unclipped Loss"| UL["L_unclipped = -advantages * ratio"]
        R --> |"Clipped Loss"| CL["L_clipped = -advantages * clip(ratio, 1-ε, 1+ε)"]
        UL --> |"max(L_unclipped, L_clipped)"| FL["Final Loss"]
        CL --> FL
    end
```

This clipping prevents excessive policy updates that could destabilize training.

Sources: [PPO with Sonic the Hedgehog/model.py:98-121]()

### Training Loops

The high-level training loop structure varies between algorithms but follows a general pattern:

```mermaid
flowchart TD
    subgraph "Training Loop Structure"
        INIT["Initialize Network"] --> COLLECT["Collect Experiences"]
        COLLECT --> PROCESS["Process Rewards/Advantages"]
        PROCESS --> UPDATE["Update Policy"]
        UPDATE --> |"Repeat"| COLLECT
    end
```

In PPO, the training loop is more sophisticated with multiple epochs of optimization on each batch of data:

```python
for update in range(1, nupdates+1):
    # Collect experiences
    obs, actions, returns, values, neglogpacs = runner.run()
    
    # Multiple epochs of optimization
    for _ in range(noptepochs):
        # Randomize the indexes
        np.random.shuffle(indices)
        
        # 0 to batch_size with batch_train_size step
        for start in range(0, batch_size, batch_train_size):
            end = start + batch_train_size
            mbinds = indices[start:end]
            slices = (arr[mbinds] for arr in (obs, actions, returns, values, neglogpacs))
            mb_losses.append(model.train(*slices, lrnow, cliprangenow))
```

Sources: [PPO with Sonic the Hedgehog/model.py:378-411]()

## Hyperparameter Management

The repository employs consistent approaches to hyperparameter management across algorithms:

| Algorithm | Learning Rate | Discount Factor | Entropy Coefficient | Other Parameters |
|-----------|---------------|-----------------|---------------------|------------------|
| REINFORCE | 0.01          | 0.95            | N/A                 | N/A              |
| PPO       | Adaptive      | 0.99            | 0.01                | cliprange = 0.2, noptepochs = 4 |

For more advanced algorithms like PPO, adaptive hyperparameters are used:

```python
def constfn(val):
    def f(_):
        return val
    return f

if isinstance(lr, float): lr = constfn(lr)
else: assert callable(lr)
if isinstance(cliprange, float): cliprange = constfn(cliprange)
else: assert callable(cliprange)
```

This allows for learning rate and clipping range schedules that change over the course of training.

Sources: [PPO with Sonic the Hedgehog/model.py:313-339]()

## Tensorboard Integration

All implementations in the repository use Tensorboard for tracking and visualizing the training process:

```python
# Setup TensorBoard Writer
writer = tf.summary.FileWriter("/tensorboard/pg/1")

## Losses
tf.summary.scalar("Loss", loss)

## Reward mean
tf.summary.scalar("Reward_mean", mean_reward_)

write_op = tf.summary.merge_all()
```

This provides real-time visualization of training metrics, including:
- Policy loss
- Value loss
- Entropy
- Mean reward
- Explained variance

Sources: [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:262-272]()

## Model Saving and Loading

The implementations provide functionality to save and load models, enabling checkpointing and resuming training:

```python
def save(save_path):
    """
    Save the model
    """
    saver = tf.train.Saver()
    saver.save(sess, save_path)

def load(load_path):
    """
    Load the model
    """
    saver = tf.train.Saver()
    print('Loading ' + load_path)
    saver.restore(sess, load_path)
```

This is particularly useful for long training runs or for deploying trained agents.

Sources: [PPO with Sonic the Hedgehog/model.py:176-189]()

---

This page has provided an overview of the common implementation details shared across different reinforcement learning algorithms in the repository. For specific algorithm implementations, please refer to the corresponding algorithm pages.

---

