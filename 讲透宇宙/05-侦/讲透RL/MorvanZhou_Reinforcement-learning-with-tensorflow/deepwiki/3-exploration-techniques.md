<!-- source: DeepWiki mcp.deepwiki.com · repo MorvanZhou/Reinforcement-learning-with-tensorflow · page 3 Exploration Techniques · fetched 2026-11-13 -->

# Exploration Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RL_cover.jpg](RL_cover.jpg)
- [contents/Curiosity_Model/Curiosity.png](contents/Curiosity_Model/Curiosity.png)

</details>



## Introduction

This page explains exploration techniques in reinforcement learning (RL), focusing on implementations in this repository. Exploration is the process by which RL agents discover effective strategies by trying different actions, rather than always exploiting what they currently believe is optimal. The repository implements both basic exploration methods (like epsilon-greedy) and advanced techniques (such as curiosity-driven exploration).

For information about the RL algorithms that use these exploration techniques, see [Core Reinforcement Learning Algorithms](#2).

## The Exploration-Exploitation Dilemma

In reinforcement learning, agents must balance between exploring new actions that might lead to better rewards and exploiting known actions that yield high rewards. This fundamental trade-off is known as the exploration-exploitation dilemma.

**Exploration-Exploitation Trade-off**
```mermaid
graph TD
    Agent["Agent"] --> ActionSelection["Action Selection"]
    ActionSelection --> Exploitation["Exploitation"]
    ActionSelection --> Exploration["Exploration"]
    Exploitation --> BestAction["Choose best known action"]
    Exploration --> RandomAction["Choose action to gather information"]
    BestAction --> Environment["Environment"]
    RandomAction --> Environment
    Environment --> Reward["Reward"]
    Reward --> Agent
```

Sources: None (conceptual diagram)

## Traditional Exploration Techniques

### Epsilon-Greedy Strategy

The epsilon-greedy strategy involves choosing the best-known action with probability 1-ε and a random action with probability ε. Several algorithms in the repository use this approach:

- Q-Learning (`contents/2_Q_Learning_maze`)
- SARSA (`contents/3_Sarsa_maze`)
- DQN (`contents/5_Deep_Q_Network`)

The implementation typically involves a simple conditional statement checking against a random value:

```python
if np.random.uniform() < epsilon:  # explore
    action = choose_random_action()
else:  # exploit
    action = choose_best_action()
```

### Noise-Based Exploration

For continuous action spaces, adding noise to actions is a common exploration strategy. The DDPG algorithm (`contents/9_Deep_Deterministic_Policy_Gradient_DDPG`) uses Ornstein-Uhlenbeck noise to perturb actions:

```python
# Action with noise for exploration
action = actor.choose_action(s) + exploration_noise()
```

**Taxonomy of Exploration Methods**
```mermaid
graph TD
    ExplorationMethods["Exploration Methods"] --> Traditional["Traditional Methods"]
    ExplorationMethods --> IntrinsicMotivation["Intrinsic Motivation"]
    
    Traditional --> EpsilonGreedy["Epsilon-Greedy (Q-Learning, SARSA, DQN)"]
    Traditional --> ActionNoise["Action Noise (DDPG)"]
    Traditional --> ParameterNoise["Parameter Noise"]
    
    IntrinsicMotivation --> CuriosityDriven["Curiosity-Driven"]
    IntrinsicMotivation --> CountBased["Count-Based"]
    
    CuriosityDriven --> CuriosityModel["Curiosity Model"]
    CuriosityDriven --> RND["Random Network Distillation"]
    
    CuriosityModel --> ForwardModel["Forward Dynamics Model"]
    CuriosityModel --> InverseModel["Inverse Dynamics Model"]
    
    RND --> FeaturePrediction["Feature Prediction"]
```

Sources:
- contents/2_Q_Learning_maze
- contents/3_Sarsa_maze
- contents/5_Deep_Q_Network
- contents/9_Deep_Deterministic_Policy_Gradient_DDPG
- contents/Curiosity_Model/

## Advanced Exploration Techniques

### Curiosity-Driven Exploration

Curiosity-driven exploration generates intrinsic rewards based on the agent's surprise or prediction error. This approach encourages the agent to explore states where it has high uncertainty.

The repository implements this technique in the `contents/Curiosity_Model/` directory. The model uses the difference between predicted and actual next states to generate intrinsic motivation rewards.

**Curiosity Model Architecture**
```mermaid
graph TD
    State["State (s)"] --> FeatureEncoder["Feature Encoder φ(s)"]
    Action["Action (a)"] --> ForwardModel["Forward Dynamics Model"]
    FeatureEncoder --> Features["State Features"]
    Features --> ForwardModel
    ForwardModel --> PredictedFeatures["Predicted Next State Features"]
    NextState["Next State (s')"] --> FeatureEncoder2["Feature Encoder φ(s')"]
    FeatureEncoder2 --> ActualFeatures["Actual Next State Features"]
    PredictedFeatures --> PredictionError["Prediction Error ||φ(s') - f(φ(s),a)||²"]
    ActualFeatures --> PredictionError
    PredictionError --> IntrinsicReward["Intrinsic Reward (r_int)"]
    ExternalReward["External Reward (r_ext)"] --> TotalReward["Total Reward = r_ext + β·r_int"]
    IntrinsicReward --> TotalReward
```

Sources: contents/Curiosity_Model/

### Random Network Distillation (RND)

Random Network Distillation is an exploration technique that also uses prediction error, but with a different approach. Rather than predicting the next state, RND tries to predict the output of a fixed, randomly initialized neural network.

The implementation is in `contents/Curiosity_Model/Random_Network_Distillation.py`.

**Random Network Distillation Architecture**
```mermaid
graph TD
    State["State (s)"] --> FixedNetwork["Fixed Random Network (target)"]
    State --> TrainableNetwork["Trainable Network (predictor)"]
    FixedNetwork --> TargetFeatures["Target Features f_target(s)"]
    TrainableNetwork --> PredictedFeatures["Predicted Features f_predictor(s)"]
    TargetFeatures --> PredictionError["Prediction Error ||f_target(s) - f_predictor(s)||²"]
    PredictedFeatures --> PredictionError
    PredictionError --> IntrinsicReward["Intrinsic Reward (r_int)"]
    ExternalReward["External Reward (r_ext)"] --> TotalReward["Total Reward = r_ext + β·r_int"]
    IntrinsicReward --> TotalReward
```

Sources: contents/Curiosity_Model/Random_Network_Distillation.py

## Integration with RL Algorithms

The exploration techniques can be integrated with various RL algorithms in the repository. The following diagram shows how exploration strategies connect to the core RL process:

**Integration with RL Algorithms**
```mermaid
graph TD
    State["State (s)"] --> Agent["RL Agent"]
    Agent --> ActionSelection["Action Selection"]
    ExplorationStrategy["Exploration Strategy"] --> ActionSelection
    ActionSelection --> Action["Action (a)"]
    Action --> Environment["Environment"]
    Environment --> NextState["Next State (s')"]
    Environment --> ExternalReward["External Reward (r_ext)"]
    NextState --> Agent
    NextState --> ExplorationStrategy
    ExplorationStrategy --> IntrinsicReward["Intrinsic Reward (r_int)"]
    IntrinsicReward --> TotalReward["Total Reward"]
    ExternalReward --> TotalReward
    TotalReward --> Agent
```

Sources:
- contents/5_Deep_Q_Network
- contents/9_Deep_Deterministic_Policy_Gradient_DDPG
- contents/10_A3C
- contents/Curiosity_Model/

## Implementation Details

### Epsilon-Greedy Implementation

In the repository, epsilon-greedy is implemented in various ways depending on the algorithm:

- In Q-Learning and SARSA, it's typically implemented with a fixed epsilon value.
- In DQN implementations, epsilon often decays over time to gradually shift from exploration to exploitation:

```python
# DQN with epsilon decay
epsilon = max(epsilon_min, epsilon * epsilon_decay)
```

### Curiosity-Driven Exploration Implementation

The Curiosity Model consists of these key components:

1. **Feature Encoder**: Extracts features from states
2. **Forward Dynamics Model**: Predicts the next state features
3. **Prediction Error Calculator**: Computes the intrinsic reward

```python
# Pseudocode for curiosity-based intrinsic reward
state_features = feature_encoder(state)
next_state_features = feature_encoder(next_state)
predicted_next_features = forward_model(state_features, action)
prediction_error = mse(predicted_next_features, next_state_features)
intrinsic_reward = prediction_error
total_reward = extrinsic_reward + beta * intrinsic_reward
```

### Random Network Distillation Implementation

The RND implementation includes:

1. **Fixed Random Network**: A randomly initialized network that's not trained
2. **Trainable Network**: A network trained to predict the output of the fixed network
3. **Prediction Error**: Used to generate intrinsic rewards

```python
# Pseudocode for RND intrinsic reward
target_features = fixed_network(state)
predicted_features = trainable_network(state)
prediction_error = mse(predicted_features, target_features)
intrinsic_reward = prediction_error
total_reward = extrinsic_reward + beta * intrinsic_reward
```

## Comparison of Exploration Techniques

| Technique | Advantages | Disadvantages | Best Use Cases | Implementation |
|-----------|------------|---------------|---------------|----------------|
| Epsilon-Greedy | Simple, low computation | Undirected exploration | Discrete action spaces, simple environments | Q-Learning, SARSA, DQN |
| Action Noise | Works in continuous spaces | May require tuning noise parameters | Continuous control tasks | DDPG |
| Curiosity Model | Directed exploration towards uncertainty | Computationally intensive | Sparse reward environments | contents/Curiosity_Model/ |
| RND | Simpler than full dynamics models | Still computationally intensive | Hard exploration problems | contents/Curiosity_Model/Random_Network_Distillation.py |

## Performance Considerations

When implementing exploration techniques, consider:

1. **Exploration-Exploitation Balance**: A proper balance is crucial. Too much exploration wastes time, while too little leads to suboptimal policies.

2. **Computational Overhead**: Intrinsic motivation methods require additional neural networks, increasing computational cost.

3. **Reward Scale**: Properly scaling intrinsic rewards relative to external rewards is important:
```python
total_reward = external_reward + beta * intrinsic_reward
```

4. **Noisy-TV Problem**: Agents can get stuck in states that generate high intrinsic rewards but don't help solve the task, like a TV showing random static.

## Summary

The repository implements a range of exploration techniques from basic epsilon-greedy to advanced curiosity-driven methods. These techniques help address the fundamental exploration-exploitation dilemma in reinforcement learning by encouraging agents to visit unfamiliar states. The intrinsic motivation approaches (Curiosity Model and RND) are particularly useful for environments with sparse or delayed rewards where traditional exploration methods struggle.

---

