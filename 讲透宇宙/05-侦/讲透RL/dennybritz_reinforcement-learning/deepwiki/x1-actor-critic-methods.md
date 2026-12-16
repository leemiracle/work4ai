<!-- source: DeepWiki mcp.deepwiki.com · repo dennybritz/reinforcement-learning · extra page Actor-Critic Methods · fetched 2026-11-13 -->

# Actor-Critic Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PolicyGradient/CliffWalk Actor Critic Solution.ipynb](PolicyGradient/CliffWalk Actor Critic Solution.ipynb)
- [PolicyGradient/CliffWalk REINFORCE with Baseline Solution.ipynb](PolicyGradient/CliffWalk REINFORCE with Baseline Solution.ipynb)
- [PolicyGradient/Continuous MountainCar Actor Critic Solution.ipynb](PolicyGradient/Continuous MountainCar Actor Critic Solution.ipynb)
- [PolicyGradient/README.md](PolicyGradient/README.md)

</details>



This page explains Actor-Critic (AC) methods as implemented in this reinforcement learning repository. Actor-Critic algorithms combine the advantages of both policy-based and value-based methods by simultaneously learning an action-selection policy (the actor) and a value function (the critic). This document covers both discrete and continuous action space implementations.

For information about general Policy Gradient methods, see [Policy Gradient Methods](#3.6), and for the advanced A3C implementation, see [Asynchronous Advantage Actor-Critic (A3C)](#3.6.2).

## Overview of Actor-Critic Methods

Actor-Critic methods belong to the family of policy gradient algorithms, but enhance them by incorporating a value function approximator (the critic) that helps evaluate the quality of actions selected by the policy (the actor). This approach reduces variance in policy updates while maintaining reasonable bias, resulting in more stable learning.

```mermaid
graph TD
    A["Policy Gradient Methods"] --> B["REINFORCE"]
    A --> C["Actor-Critic Methods"]
    C --> D["AC for Discrete Actions"]
    C --> E["AC for Continuous Actions"]
    C --> F["Asynchronous Advantage Actor-Critic (A3C)"]
    
    classDef default stroke:#333,stroke-width:1px
```

**Actor-Critic Architecture and Workflow**

Sources: [PolicyGradient/README.md:15-28](), [PolicyGradient/Continuous MountainCar Actor Critic Solution.ipynb:123-217](), [PolicyGradient/CliffWalk Actor Critic Solution.ipynb:47-129]()

## Core Components

Actor-Critic algorithms consist of two main components:

1. **Actor**: Learns a policy π(a|s) that maps states to actions or action probabilities
2. **Critic**: Evaluates the actor's policy by learning a value function V(s) or action-value function Q(s,a)

```mermaid
graph TB
    subgraph "Actor-Critic Architecture"
        E["Environment"] --> S["State s"]
        S --> A["Actor π(a|s)"]
        S --> C["Critic V(s)"]
        A --> AC["Action a"]
        AC --> E
        E --> R["Reward r"]
        R --> C
        R --> TD["TD-Error δ = r + γV(s') - V(s)"]
        C --> TD
        TD --> A
    end
    
    classDef default stroke:#333,stroke-width:1px
```

### Advantage Estimation

A key concept in Actor-Critic methods is the advantage function, which measures how much better an action is compared to the average action in a state:

A(s,a) = Q(s,a) - V(s)

In practice, the TD-error is often used as an unbiased sample of the advantage function:

δ = r + γV(s') - V(s)

This TD-error is used to update both the actor and critic networks.

Sources: [PolicyGradient/README.md:20-24](), [PolicyGradient/Continuous MountainCar Actor Critic Solution.ipynb:274-284]()

## Implementation for Discrete Action Spaces

The implementation for discrete action spaces uses tabular or neural network function approximators to represent both the policy and value functions.

```mermaid
graph TB
    subgraph "Discrete Action Space Implementation"
        S["State s"] --> PE["PolicyEstimator\nOutputs: Action Probabilities"]
        S --> VE["ValueEstimator\nOutputs: State Value V(s)"]
        PE --> A["Action a ~ π(a|s)"]
        A --> E["Environment"]
        E --> R["Reward r"]
        E --> NS["Next State s'"]
        NS --> VE2["Value V(s')"]
        R --> TD["TD-Error\nδ = r + γV(s') - V(s)"]
        VE --> TD
        VE2 --> TD
        TD --> VU["Value Update\nTarget = r + γV(s')"]
        TD --> PU["Policy Update\nUsing TD-Error as Advantage"]
    end
    
    classDef default stroke:#333,stroke-width:1px
```

### Policy Estimator

The `PolicyEstimator` class implements a policy network that outputs action probabilities given a state:

```python
class PolicyEstimator():
    def __init__(self, learning_rate=0.01, scope="policy_estimator"):
        # Build a neural network that takes a state and outputs action probabilities
        # Define loss function and training operation
        
    def predict(self, state, sess=None):
        # Return action probabilities for a state
        
    def update(self, state, target, action, sess=None):
        # Update policy network with TD-error as advantage
```

### Value Estimator

The `ValueEstimator` class implements a value network that estimates the state-value function:

```python
class ValueEstimator():
    def __init__(self, learning_rate=0.1, scope="value_estimator"):
        # Build a neural network that takes a state and outputs value estimate
        # Define loss function and training operation
        
    def predict(self, state, sess=None):
        # Return value estimate for a state
        
    def update(self, state, target, sess=None):
        # Update value network with TD target
```

### The Actor-Critic Algorithm

The main algorithm ties together the policy and value estimators:

```python
def actor_critic(env, estimator_policy, estimator_value, num_episodes, discount_factor=1.0):
    for i_episode in range(num_episodes):
        state = env.reset()
        
        for t in itertools.count():
            # Take a step
            action = estimator_policy.predict(state)
            next_state, reward, done, _ = env.step(action)
            
            # Calculate TD Target and TD Error
            value_next = estimator_value.predict(next_state)
            td_target = reward + discount_factor * value_next
            td_error = td_target - estimator_value.predict(state)
            
            # Update the value estimator
            estimator_value.update(state, td_target)
            
            # Update the policy estimator
            # using the td error as our advantage estimate
            estimator_policy.update(state, td_error, action)
            
            if done:
                break
                
            state = next_state
```

Sources: [PolicyGradient/CliffWalk Actor Critic Solution.ipynb:47-129](), [PolicyGradient/CliffWalk Actor Critic Solution.ipynb:139-207]()

## Implementation for Continuous Action Spaces

For continuous action spaces, the policy network outputs parameters of a probability distribution (typically a Gaussian) over actions rather than discrete probabilities.

```mermaid
graph TB
    subgraph "Continuous Action Space Implementation"
        S["State s"] --> F["Feature Extraction\nRBF Featurization"]
        F --> PE["PolicyEstimator\nOutputs: μ and σ for Normal Distribution"]
        F --> VE["ValueEstimator\nOutputs: State Value V(s)"]
        PE --> ND["Normal Distribution\nN(μ, σ)"]
        ND --> A["Action a ~ N(μ, σ)"]
        A --> E["Environment"]
        E --> R["Reward r"]
        E --> NS["Next State s'"]
        NS --> VE2["Value V(s')"]
        R --> TD["TD-Error\nδ = r + γV(s') - V(s)"]
        VE --> TD
        VE2 --> TD
        TD --> VU["Value Update\nTarget = r + γV(s')"]
        TD --> PU["Policy Update\nUsing TD-Error as Advantage"]
    end
    
    classDef default stroke:#333,stroke-width:1px
```

### Feature Extraction

For complex continuous state spaces like MountainCar, the implementation uses Radial Basis Function (RBF) kernels to transform the raw state into feature vectors:

```python
# Feature extraction
observation_examples = np.array([env.observation_space.sample() for x in range(10000)])
scaler = sklearn.preprocessing.StandardScaler()
featurizer = sklearn.pipeline.FeatureUnion([
    ("rbf1", RBFSampler(gamma=5.0, n_components=100)),
    ("rbf2", RBFSampler(gamma=2.0, n_components=100)),
    ("rbf3", RBFSampler(gamma=1.0, n_components=100)),
    ("rbf4", RBFSampler(gamma=0.5, n_components=100))
])
```

### Policy Estimator for Continuous Actions

The policy estimator for continuous actions outputs the mean (μ) and standard deviation (σ) of a normal distribution:

```python
class PolicyEstimator():
    def __init__(self, learning_rate=0.01, scope="policy_estimator"):
        # Build networks for the mean (μ) and standard deviation (σ)
        self.mu = tf.contrib.layers.fully_connected(
            inputs=tf.expand_dims(self.state, 0),
            num_outputs=1,
            activation_fn=None)
        self.sigma = tf.contrib.layers.fully_connected(
            inputs=tf.expand_dims(self.state, 0),
            num_outputs=1,
            activation_fn=None)
        self.sigma = tf.nn.softplus(self.sigma) + 1e-5
        self.normal_dist = tf.contrib.distributions.Normal(self.mu, self.sigma)
        self.action = self.normal_dist._sample_n(1)
        
        # Loss and training op
        self.loss = -self.normal_dist.log_prob(self.action) * self.target
        # Add cross entropy cost to encourage exploration
        self.loss -= 1e-1 * self.normal_dist.entropy()
```

### Actor-Critic Algorithm

The actor-critic algorithm for continuous action spaces follows the same pattern as for discrete spaces, but with continuous actions sampled from the normal distribution:

```python
def actor_critic(env, estimator_policy, estimator_value, num_episodes, discount_factor=1.0):
    for i_episode in range(num_episodes):
        state = env.reset()
        
        for t in itertools.count():
            # Take a step with continuous action
            action = estimator_policy.predict(state)
            next_state, reward, done, _ = env.step(action)
            
            # Calculate TD Target and TD Error
            value_next = estimator_value.predict(next_state)
            td_target = reward + discount_factor * value_next
            td_error = td_target - estimator_value.predict(state)
            
            # Update the value estimator
            estimator_value.update(state, td_target)
            
            # Update the policy estimator using td error as advantage
            estimator_policy.update(state, td_error, action)
            
            if done:
                break
                
            state = next_state
```

Sources: [PolicyGradient/Continuous MountainCar Actor Critic Solution.ipynb:81-95](), [PolicyGradient/Continuous MountainCar Actor Critic Solution.ipynb:123-217](), [PolicyGradient/Continuous MountainCar Actor Critic Solution.ipynb:228-296]()

## Comparison with Other Methods

Actor-Critic methods combine the strengths of both policy-based and value-based approaches:

| Method | Characteristics | Advantages | Disadvantages |
|--------|----------------|------------|---------------|
| **Pure Policy Gradient (REINFORCE)** | Uses Monte Carlo returns to update policy | No bias in policy gradient estimates | High variance, sample inefficient |
| **Value-based (Q-Learning)** | Learns state-action values | More sample efficient | Cannot handle continuous action spaces directly |
| **Actor-Critic** | Learns both policy and value function | Reduces variance while maintaining reasonable bias, handles continuous actions | More complex to implement |
| **A3C** | Asynchronous version of Actor-Critic | Parallel training, more stable | Requires multiple workers/threads |

### Key Advantages of Actor-Critic Methods

1. **Reduced Variance**: By using TD learning instead of Monte Carlo returns, variance in updates is reduced
2. **Online Updates**: Can update after each step rather than waiting for episode completion
3. **Continuous Actions**: Natural extension to continuous action spaces
4. **Sample Efficiency**: Generally more sample efficient than pure policy gradient methods

Sources: [PolicyGradient/README.md:15-28]()

## Implementation Details

Both discrete and continuous implementations use TensorFlow for building the neural networks. The key differences are:

1. **Output Representation**:
   - Discrete: Action probabilities through softmax
   - Continuous: Mean and standard deviation of a normal distribution

2. **Action Selection**:
   - Discrete: Sample from categorical distribution
   - Continuous: Sample from normal distribution

3. **Loss Function**:
   - Discrete: -log(π(a|s)) * advantage
   - Continuous: -log_prob(action) * advantage, with added entropy term

4. **Environment**:
   - Discrete: CliffWalking (grid world)
   - Continuous: MountainCar-Continuous

Sources: [PolicyGradient/CliffWalk Actor Critic Solution.ipynb:47-86](), [PolicyGradient/Continuous MountainCar Actor Critic Solution.ipynb:123-172]()

## Code Integration Diagram

The following diagram shows how the Actor-Critic implementation integrates with the broader reinforcement learning framework in this repository:

```mermaid
graph TD
    subgraph "Repository Structure"
        RL["Reinforcement Learning Repository"]
        RL --> PG["PolicyGradient Package"]
        PG --> REINF["REINFORCE Implementation"]
        PG --> AC["Actor-Critic Implementation"]
        AC --> DAC["Discrete Action\nCliffWalk Actor Critic"]
        AC --> CAC["Continuous Action\nMountainCar Actor Critic"]
        PG --> A3C["A3C Implementation"]
    end
    
    subgraph "Actor-Critic Components"
        ACModule["Actor-Critic Implementation"]
        ACModule --> PE["PolicyEstimator Class"]
        ACModule --> VE["ValueEstimator Class"]
        ACModule --> ACFunc["actor_critic() Function"]
        PE --> PRED_P["predict() Method"]
        PE --> UPD_P["update() Method"]
        VE --> PRED_V["predict() Method"]
        VE --> UPD_V["update() Method"]
        ACFunc --> LOOP_E["Episode Loop"]
        LOOP_E --> LOOP_S["Step Loop"]
        LOOP_S --> PRED_A["Predict Action"]
        LOOP_S --> CALC_TD["Calculate TD-Error"]
        LOOP_S --> UPD_V_CALL["Update Value"]
        LOOP_S --> UPD_P_CALL["Update Policy"]
    end
    
    DAC --> ACModule
    CAC --> ACModule
    
    classDef default stroke:#333,stroke-width:1px
```

Sources: [PolicyGradient/README.md:3-27](), [PolicyGradient/CliffWalk Actor Critic Solution.ipynb:47-207](), [PolicyGradient/Continuous MountainCar Actor Critic Solution.ipynb:123-296]()

## Summary

Actor-Critic methods represent a powerful hybrid approach in reinforcement learning by combining policy-based and value-based learning. The implementation in this repository provides examples for both discrete action spaces (CliffWalk environment) and continuous action spaces (MountainCar-Continuous environment). 

The key innovation of Actor-Critic methods is using the critic (value function) to provide a more informed baseline for policy updates, which helps reduce variance in the learning process while still allowing direct policy optimization. This approach forms the foundation for more advanced algorithms like A3C, which builds on these concepts by adding parallel training of multiple actor-critic agents.

Sources: [PolicyGradient/README.md:15-28](), [PolicyGradient/CliffWalk Actor Critic Solution.ipynb](), [PolicyGradient/Continuous MountainCar Actor Critic Solution.ipynb]()

---

