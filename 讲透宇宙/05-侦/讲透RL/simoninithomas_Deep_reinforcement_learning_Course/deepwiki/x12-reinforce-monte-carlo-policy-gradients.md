<!-- source: DeepWiki mcp.deepwiki.com · repo simoninithomas/Deep_reinforcement_learning_Course · extra page REINFORCE Monte Carlo Policy Gradients · fetched 2026-12-07 -->

# REINFORCE Monte Carlo Policy Gradients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb](Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb)
- [Policy Gradients/Cartpole/assets/catpole.png](Policy Gradients/Cartpole/assets/catpole.png)
- [Policy Gradients/Cartpole/models/checkpoint](Policy Gradients/Cartpole/models/checkpoint)
- [Policy Gradients/Cartpole/models/model.ckpt.data-00000-of-00001](Policy Gradients/Cartpole/models/model.ckpt.data-00000-of-00001)
- [Policy Gradients/Cartpole/models/model.ckpt.index](Policy Gradients/Cartpole/models/model.ckpt.index)
- [Policy Gradients/Cartpole/models/model.ckpt.meta](Policy Gradients/Cartpole/models/model.ckpt.meta)
- [Policy Gradients/Doom Deathmatch/Doom-deathmatch REINFORCE Monte Carlo Policy gradients.ipynb](Policy Gradients/Doom Deathmatch/Doom-deathmatch REINFORCE Monte Carlo Policy gradients.ipynb)
- [Policy Gradients/Doom Deathmatch/defend_the_center.cfg](Policy Gradients/Doom Deathmatch/defend_the_center.cfg)
- [Policy Gradients/Doom Deathmatch/defend_the_center.wad](Policy Gradients/Doom Deathmatch/defend_the_center.wad)
- [Policy Gradients/Doom Deathmatch/health_gathering.wad](Policy Gradients/Doom Deathmatch/health_gathering.wad)
- [Policy Gradients/Doom Deathmatch/models/models.rar](Policy Gradients/Doom Deathmatch/models/models.rar)
- [Policy Gradients/Doom Deathmatch/state.png](Policy Gradients/Doom Deathmatch/state.png)
- [Policy Gradients/Doom Deathmatch/vizdoom.zip](Policy Gradients/Doom Deathmatch/vizdoom.zip)
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb](Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb)
- [Policy Gradients/Doom/_vizdoom.ini](Policy Gradients/Doom/_vizdoom.ini)
- [Policy Gradients/Doom/assets/Preview.png](Policy Gradients/Doom/assets/Preview.png)

</details>



This page documents the implementation of the REINFORCE Monte Carlo Policy Gradient algorithm in the Deep Reinforcement Learning Course repository. REINFORCE is a policy-based reinforcement learning algorithm that directly optimizes a parameterized policy using gradient ascent on the expected return. The implementations in this repository showcase REINFORCE applied to both simple environments (Cartpole) and complex 3D environments (Doom).

For information about more advanced policy gradient methods like A2C, see [Advantage Actor-Critic (A2C)](#2.2). For PPO, see [Proximal Policy Optimization (PPO)](#2.3).

## Algorithm Overview

REINFORCE is a Monte Carlo policy gradient method that:
1. Samples complete episodes using the current policy
2. Uses the episode returns to update the policy
3. Aims to increase the probability of actions that led to higher returns and decrease the probability of actions that led to lower returns

```mermaid
flowchart TD
    A["Initialize Policy Parameters θ"] --> B["Sample Episode Using Policy π_θ"]
    B --> C["Calculate Discounted Returns G_t"]
    C --> D["Normalize Returns"]
    D --> E["Calculate Policy Gradient Loss"]
    E --> F["Update Policy Parameters θ"]
    F --> G{"Converged?"}
    G -->|"No"| B
    G -->|"Yes"| H["Return Optimized Policy π_θ"]
```

Sources:
- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:67-272]()
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:96-145]()

## Mathematical Foundation

The REINFORCE algorithm is based on the policy gradient theorem. The objective is to maximize the expected return:

$$J(\theta) = \mathbb{E}_{\pi_\theta} \left[ \sum_{t=0}^{T} \gamma^t r_t \right]$$

The policy gradient is:

$$\nabla_\theta J(\theta) = \mathbb{E}_{\pi_\theta} \left[ \sum_{t=0}^{T} \nabla_\theta \log \pi_\theta(a_t|s_t) G_t \right]$$

Where:
- $\theta$ are the policy parameters
- $\pi_\theta(a_t|s_t)$ is the probability of taking action $a_t$ in state $s_t$
- $G_t = \sum_{k=t}^{T} \gamma^{k-t} r_k$ is the discounted return from time step $t$

In practice, we estimate this gradient using sampled episodes and update the policy parameters using gradient ascent.

Sources:
- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:67-73]()
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:100-104]()

## Implementation Details

### Discount and Normalize Rewards

A key component of REINFORCE is the processing of rewards. The function below discounts the rewards and normalizes them to reduce variance:

```python
def discount_and_normalize_rewards(episode_rewards):
    discounted_episode_rewards = np.zeros_like(episode_rewards)
    cumulative = 0.0
    for i in reversed(range(len(episode_rewards))):
        cumulative = cumulative * gamma + episode_rewards[i]
        discounted_episode_rewards[i] = cumulative
    
    mean = np.mean(discounted_episode_rewards)
    std = np.std(discounted_episode_rewards)
    discounted_episode_rewards = (discounted_episode_rewards - mean) / (std)
    
    return discounted_episode_rewards
```

This function:
1. Calculates cumulative discounted rewards by iterating backward through the rewards
2. Normalizes the rewards to have zero mean and unit variance

Sources:
- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:160-178]()
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:334-345]()

### Neural Network Architecture

#### Cartpole Network

For the Cartpole environment, a simple feed-forward neural network is used:

```mermaid
flowchart LR
    subgraph "Neural Network Architecture - Cartpole"
        input["Input Layer
        (State Size=4)"] --> fc1["Fully Connected
        (10 neurons)
        ReLU"]
        fc1 --> fc2["Fully Connected
        (Action Size=2)
        ReLU"]
        fc2 --> fc3["Fully Connected
        (Action Size=2)"]
        fc3 --> softmax["Softmax
        (Action Probabilities)"]
    end
```

Sources:
- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:206-244]()
- [Policy Gradients/Cartpole/assets/catpole.png]()

#### Doom Network

For the Doom environment, a convolutional neural network is used to process image frames:

```mermaid
flowchart LR
    subgraph "Neural Network Architecture - Doom"
        input["Input Layer
        (84x84x4 Stacked Frames)"] --> conv1["Conv1
        (32 filters, 8x8)
        BatchNorm, ELU"]
        conv1 --> conv2["Conv2
        (64 filters, 4x4)
        BatchNorm, ELU"]
        conv2 --> conv3["Conv3
        (128 filters, 4x4)
        BatchNorm, ELU"]
        conv3 --> flat["Flatten Layer"]
        flat --> fc1["Fully Connected
        (512 neurons)
        ELU"]
        fc1 --> logits["Fully Connected
        (Action Size=3)"]
        logits --> softmax["Softmax
        (Action Probabilities)"]
    end
```

Sources:
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:408-527]()
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:399-400]()

### Training Pipeline

The training process follows these steps:

```mermaid
flowchart TD
    subgraph "REINFORCE Training Pipeline"
        init["Initialize Environment
        and Neural Network"] --> episode["Start New Episode"]
        episode --> action["Choose Action from Policy"]
        action --> step["Take Action in Environment"]
        step --> store["Store State, Action, Reward"]
        store --> check{"Episode Done?"}
        check -->|"No"| action
        check -->|"Yes"| discount["Discount and
        Normalize Rewards"]
        discount --> loss["Calculate Policy Gradient Loss"]
        loss --> update["Update Policy Parameters"]
        update --> continue{"Training Complete?"}
        continue -->|"No"| episode
        continue -->|"Yes"| end["Return Trained Policy"]
    end
```

Sources:
- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:280-301]()
- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:302-680]()
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:579-670]()

## Environment-Specific Implementations

### Cartpole Implementation

In the Cartpole environment:
- State has 4 dimensions (position, velocity, pole angle, pole velocity)
- 2 possible actions (move left or right)
- The episode ends if the pole falls too far from vertical or the cart moves too far from the center
- Reward of +1 is received for each timestep the pole remains upright

The training loop:

```python
for episode in range(max_episodes):
    state = env.reset()
    episode_rewards = []
    actions_one_hot = []
    states = []
    
    while True:
        # Get action probability distribution
        action_probabilities = sess.run(action_distribution, feed_dict={input_: state.reshape(1, state_size)})
        
        # Choose action according to the probability distribution
        action = np.random.choice(range(action_probabilities.shape[1]), p=action_probabilities.ravel())
        
        # Perform action
        new_state, reward, done, _ = env.step(action)
        
        # Store states, actions, rewards
        states.append(state)
        action_one_hot = np.zeros(action_size)
        action_one_hot[action] = 1
        actions_one_hot.append(action_one_hot)
        episode_rewards.append(reward)
        
        if done:
            # Calculate discounted returns
            discounted_rewards = discount_and_normalize_rewards(episode_rewards)
            
            # Update policy
            loss_, _ = sess.run([loss, train_opt], feed_dict={input_: np.vstack(states),
                                                             actions: np.vstack(actions_one_hot),
                                                             discounted_episode_rewards_: discounted_rewards})
            break
        
        state = new_state
```

Sources:
- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:302-680]()

### Doom Implementation

For Doom, additional preprocessing steps are needed:

1. **Frame Preprocessing**:
   - Crop to remove irrelevant parts of the screen
   - Normalize pixel values to [0,1]
   - Resize to 84x84 pixels (for Doom Health) or 100x160 (for Doom Deathmatch)

2. **Frame Stacking**:
   - Stack 4 consecutive frames to capture motion information
   - For new episodes, duplicate the first frame 4 times

The policy is trained in batches:

```python
def make_batch(batch_size, stacked_frames):
    # Initialize stores for states, actions, rewards
    states, actions, rewards_of_episode, rewards_of_batch, discounted_rewards = [], [], [], [], []
    
    episode_num = 1
    game.new_episode()
    state = game.get_state().screen_buffer
    state, stacked_frames = stack_frames(stacked_frames, state, True)

    while True:
        # Choose action from policy
        action_probability_distribution = sess.run(PGNetwork.action_distribution, 
                                                 feed_dict={PGNetwork.inputs_: state.reshape(1, *state_size)})
        
        # Sample action from distribution
        action = np.random.choice(range(action_probability_distribution.shape[1]), 
                                p=action_probability_distribution.ravel())
        action = possible_actions[action]

        # Perform action
        reward = game.make_action(action)
        done = game.is_episode_finished()

        # Store results
        states.append(state)
        actions.append(action)
        rewards_of_episode.append(reward)
        
        if done:
            # Process episode end
            rewards_of_batch.append(rewards_of_episode)
            discounted_rewards.append(discount_and_normalize_rewards(rewards_of_episode))
            
            # If batch is complete, break
            if len(np.concatenate(rewards_of_batch)) > batch_size:
                break
                
            # Reset for next episode
            rewards_of_episode = []
            episode_num += 1
            game.new_episode()
            
        # ...
```

Sources:
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:240-254]()
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:286-315]()
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:604-670]()
- [Policy Gradients/Doom Deathmatch/Doom-deathmatch REINFORCE Monte Carlo Policy gradients.ipynb:234-250]()

## Loss Function and Optimization

The loss function for both implementations uses softmax cross-entropy with the discounted rewards as weights:

```python
# For Cartpole
neg_log_prob = tf.nn.softmax_cross_entropy_with_logits_v2(logits=fc3, labels=actions)
loss = tf.reduce_mean(neg_log_prob * discounted_episode_rewards_)
train_opt = tf.train.AdamOptimizer(learning_rate).minimize(loss)

# For Doom (similar structure)
neg_log_prob = tf.nn.softmax_cross_entropy_with_logits_v2(logits=self.logits, labels=self.actions)
loss = tf.reduce_mean(neg_log_prob * self.discounted_episode_rewards_)
train_opt = tf.train.RMSPropOptimizer(self.learning_rate).minimize(self.loss)
```

Sources:
- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:235-244]()
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:518-527]()

## Key Hyperparameters

The following table shows key hyperparameters used in the implementations:

| Hyperparameter | Cartpole | Doom |
|----------------|----------|------|
| Learning Rate | 0.01 | 0.002 |
| Discount Factor (gamma) | 0.95 | 0.95 |
| Max Episodes | 300 | N/A |
| Batch Size | N/A | 1000 timesteps |
| State Size | 4 | [84,84,4] |
| Action Size | 2 | 3 |

Sources:
- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:143-150]()
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:365-378]()

## Limitations and Challenges

### High Variance

REINFORCE suffers from high variance in gradient estimates because:
1. It uses complete episode returns
2. Returns can vary significantly between episodes
3. Credit assignment is difficult (all actions get credit/blame for all future rewards)

Normalization of returns helps reduce variance but doesn't eliminate the problem.

### Sample Inefficiency

REINFORCE is sample inefficient because:
1. It uses Monte Carlo sampling (complete episodes)
2. It requires many episodes to estimate the gradient accurately
3. Each episode only provides a single gradient update

### Convergence Issues

The algorithm may converge to a suboptimal policy due to:
1. Getting stuck in local optima
2. High variance in gradient estimates
3. Sensitivity to learning rate and other hyperparameters

## Conclusion

REINFORCE is a fundamental policy gradient algorithm that forms the basis for more advanced methods. While it has limitations, it can work well on simple environments like Cartpole. For more complex environments like Doom, it requires careful implementation and tuning.

Advanced policy gradient methods like [A2C](#2.2) and [PPO](#2.3) build upon REINFORCE by introducing baseline functions and other techniques to reduce variance and improve sample efficiency.

Sources:
- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:14-62]()
- [Policy Gradients/Doom/Doom REINFORCE Monte Carlo Policy gradients.ipynb:14-63]()

---

