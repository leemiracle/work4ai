<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/agents · page 4 Bandit Agents · fetched 2026-11-13 -->

# Bandit Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_agents/bandits/agents/dropout_thompson_sampling_agent.py](tf_agents/bandits/agents/dropout_thompson_sampling_agent.py)
- [tf_agents/bandits/agents/dropout_thompson_sampling_agent_test.py](tf_agents/bandits/agents/dropout_thompson_sampling_agent_test.py)
- [tf_agents/bandits/agents/greedy_reward_prediction_agent.py](tf_agents/bandits/agents/greedy_reward_prediction_agent.py)
- [tf_agents/bandits/agents/greedy_reward_prediction_agent_test.py](tf_agents/bandits/agents/greedy_reward_prediction_agent_test.py)
- [tf_agents/bandits/agents/neural_epsilon_greedy_agent.py](tf_agents/bandits/agents/neural_epsilon_greedy_agent.py)
- [tf_agents/bandits/agents/neural_epsilon_greedy_agent_test.py](tf_agents/bandits/agents/neural_epsilon_greedy_agent_test.py)
- [tf_agents/bandits/agents/neural_linucb_agent.py](tf_agents/bandits/agents/neural_linucb_agent.py)
- [tf_agents/bandits/agents/neural_linucb_agent_test.py](tf_agents/bandits/agents/neural_linucb_agent_test.py)
- [tf_agents/bandits/agents/utils.py](tf_agents/bandits/agents/utils.py)
- [tf_agents/bandits/agents/utils_test.py](tf_agents/bandits/agents/utils_test.py)
- [tf_agents/bandits/policies/greedy_reward_prediction_policy.py](tf_agents/bandits/policies/greedy_reward_prediction_policy.py)
- [tf_agents/bandits/policies/greedy_reward_prediction_policy_test.py](tf_agents/bandits/policies/greedy_reward_prediction_policy_test.py)
- [tf_agents/bandits/policies/neural_linucb_policy.py](tf_agents/bandits/policies/neural_linucb_policy.py)
- [tf_agents/bandits/policies/neural_linucb_policy_test.py](tf_agents/bandits/policies/neural_linucb_policy_test.py)

</details>



This document explains the Bandit Agents system in TF-Agents, a collection of specialized agents for solving contextual multi-armed bandit problems. Bandit agents are designed to balance exploration and exploitation in decision-making scenarios where an agent must choose from multiple actions based on contextual information, receiving feedback only for the chosen action.

For information about reinforcement learning agents that work with sequential decision-making problems, see [Reinforcement Learning Agents](#3).

## Overview

Bandit agents in TF-Agents implement various algorithms for contextual multi-armed bandit problems. These agents share a common architecture but differ in their exploration strategies and underlying algorithms. They typically use neural networks to predict rewards for different actions and employ various strategies to balance exploration and exploitation.

```mermaid
graph TD
    subgraph "Bandit Agents System"
        TFAgent["TFAgent"] --> BanditAgent["BanditAgent"]
        BanditAgent --> Greedy["GreedyRewardPredictionAgent"]
        BanditAgent --> LinUCB["NeuralLinUCBAgent"]
        Greedy --> EpsGreedy["NeuralEpsilonGreedyAgent"]
        Greedy --> Thompson["DropoutThompsonSamplingAgent"]
    end
    
    subgraph "Support Components"
        Network["Reward Network"]
        Policy["Bandit Policy"]
        Constraints["Action Constraints"]
        ReplayBuffers["Replay Buffers"]
    end
    
    Greedy --> Network
    LinUCB --> Network
    Greedy --> Policy
    LinUCB --> Policy
    Policy --> Constraints
```

Sources: 
- [tf_agents/bandits/agents/greedy_reward_prediction_agent.py](tf_agents/bandits/agents/greedy_reward_prediction_agent.py)
- [tf_agents/bandits/agents/neural_linucb_agent.py](tf_agents/bandits/agents/neural_linucb_agent.py)
- [tf_agents/bandits/agents/neural_epsilon_greedy_agent.py](tf_agents/bandits/agents/neural_epsilon_greedy_agent.py)
- [tf_agents/bandits/agents/dropout_thompson_sampling_agent.py](tf_agents/bandits/agents/dropout_thompson_sampling_agent.py)

## Agent Types

TF-Agents provides several bandit agent implementations, each with different exploration strategies:

### Greedy Reward Prediction Agent

The `GreedyRewardPredictionAgent` is the base implementation that uses a neural network to predict rewards and takes greedy actions based on those predictions.

```mermaid
graph TD
    subgraph "GreedyRewardPredictionAgent Architecture"
        Observation["Observation"] --> RewardNetwork["Reward Network"]
        RewardNetwork --> RewardPredictions["Reward Predictions"]
        RewardPredictions --> GreedyAction["Greedy Action Selection"]
        GreedyAction --> Policy["GreedyRewardPredictionPolicy"]
        Reward["Reward Signal"] --> Loss["Training Loss"]
        Loss --> UpdateNetwork["Update Network"]
    end
```

Key features:
- Uses a neural network to predict rewards for each action
- Takes the action with the highest predicted reward
- Supports action masking through observation splitting
- Can incorporate constraints on actions
- Supports Laplacian smoothing for actions with graph structure
- Handles per-arm features for personalized recommendations

Training flow:
1. Process experience data (observations, actions, rewards)
2. Compute reward predictions from the network
3. Calculate loss based on the difference between predicted and actual rewards
4. Apply optional Laplacian smoothing if actions have a graph structure
5. Update the network using gradient descent

Sources:
- [tf_agents/bandits/agents/greedy_reward_prediction_agent.py:41-447](tf_agents/bandits/agents/greedy_reward_prediction_agent.py:41-447)
- [tf_agents/bandits/policies/greedy_reward_prediction_policy.py:24-61](tf_agents/bandits/policies/greedy_reward_prediction_policy.py:24-61)

### Neural LinUCB Agent

The `NeuralLinUCBAgent` combines deep learning with the Linear Upper Confidence Bound (LinUCB) algorithm to balance exploration and exploitation.

```mermaid
graph TD
    subgraph "NeuralLinUCBAgent Architecture"
        Observation["Observation"] --> EncodingNetwork["Encoding Network"]
        EncodingNetwork --> Features["Encoded Features"]
        
        Features --> RewardLayer["Reward Layer\n(During Initial Training)"]
        Features --> LinUCB["LinUCB Algorithm\n(After Initial Training)"]
        
        RewardLayer --> RewardPredictions["Reward Predictions"]
        LinUCB --> UCBScores["UCB Scores"]
        
        RewardPredictions --> ActionSelector["Action Selector"]
        UCBScores --> ActionSelector
        
        ActionFromRewardLayer["actions_from_reward_layer"] --> ActionSelector
        
        ActionSelector --> Policy["NeuralLinUCBPolicy"]
    end
```

Key features:
- Uses an encoding network to extract features from observations
- Initially trains using direct reward prediction (epsilon-greedy exploration)
- After a set number of training steps, switches to LinUCB for more efficient exploration
- Maintains covariance matrices and data vectors for LinUCB calculations
- Computes confidence bounds for exploration
- Supports both global-only and per-arm observation models

Training flow:
1. Process experience data
2. If still in initial training phase:
   - Train the encoding network to predict rewards directly
3. If in LinUCB phase:
   - Update covariance matrices and data vectors for LinUCB
   - Use LinUCB algorithm for action selection with confidence bounds

Sources:
- [tf_agents/bandits/agents/neural_linucb_agent.py:100-687](tf_agents/bandits/agents/neural_linucb_agent.py:100-687)
- [tf_agents/bandits/policies/neural_linucb_policy.py:39-420](tf_agents/bandits/policies/neural_linucb_policy.py:39-420)

### Neural Epsilon Greedy Agent

The `NeuralEpsilonGreedyAgent` extends the greedy agent by adding epsilon-greedy exploration.

Key features:
- With probability ε, selects a random action
- With probability 1-ε, selects the greedy action
- Inherits all functionality from `GreedyRewardPredictionAgent`
- Simple but effective exploration strategy

Sources:
- [tf_agents/bandits/agents/neural_epsilon_greedy_agent.py:37-164](tf_agents/bandits/agents/neural_epsilon_greedy_agent.py:37-164)

### Dropout Thompson Sampling Agent

The `DropoutThompsonSamplingAgent` implements Thompson sampling through dropout in neural networks.

Key features:
- Uses dropout in neural networks to approximate Bayesian posterior sampling
- Can apply dropout to all layers or just the top layer
- Supports heteroscedastic modeling (estimating both mean and variance)
- Balances exploration and exploitation through Bayesian uncertainty
- Inherits core functionality from `GreedyRewardPredictionAgent`

Sources:
- [tf_agents/bandits/agents/dropout_thompson_sampling_agent.py:40-194](tf_agents/bandits/agents/dropout_thompson_sampling_agent.py:40-194)

## Core Components and Workflow

The bandit agents share common core components and a similar workflow:

```mermaid
sequenceDiagram
    participant Env as Environment
    participant Agent as Bandit Agent
    participant Policy as Bandit Policy
    participant Network as Reward Network
    
    Env->>Agent: TimeStep(observation)
    Agent->>Policy: Pass observation
    Policy->>Network: Encode & predict rewards
    Network->>Policy: Reward predictions
    Policy->>Agent: Selected action
    Agent->>Env: Action
    Env->>Agent: TimeStep(observation, reward)
    
    loop Training
        Agent->>Network: Update based on observed reward
    end
```

### Agent-Policy-Network Relationship

Bandit agents follow a structure where:

1. The agent contains the training logic and orchestrates the overall workflow
2. The policy determines action selection based on reward predictions
3. The network processes observations and predicts rewards

This separation allows for reusing network architectures and policies across different agent implementations.

| Component | Responsibility | Example Classes |
|-----------|----------------|-----------------|
| Agent | Training, exploration strategy, overall control | `GreedyRewardPredictionAgent`, `NeuralLinUCBAgent` |
| Policy | Action selection, handling action constraints | `GreedyRewardPredictionPolicy`, `NeuralLinUCBPolicy` |
| Network | Feature extraction, reward prediction | Any TF-Agents `Network` (custom or provided) |

Sources:
- [tf_agents/bandits/agents/greedy_reward_prediction_agent.py:41-447](tf_agents/bandits/agents/greedy_reward_prediction_agent.py:41-447)
- [tf_agents/bandits/policies/greedy_reward_prediction_policy.py:24-61](tf_agents/bandits/policies/greedy_reward_prediction_policy.py:24-61)
- [tf_agents/bandits/policies/neural_linucb_policy.py:39-420](tf_agents/bandits/policies/neural_linucb_policy.py:39-420)

## Advanced Features

### Per-Arm Features

Bandit agents can handle two types of observation models:

1. **Global-only features**: Each action is evaluated using the same observation
2. **Per-arm features**: Each action has its own feature vector, allowing for personalized recommendations

When using per-arm features:
- The reward network must process each arm's features individually
- The agent keeps track of selected arm features for more efficient training
- Only one sample count is maintained instead of one per action

Sources:
- [tf_agents/bandits/agents/greedy_reward_prediction_agent.py:157-173](tf_agents/bandits/agents/greedy_reward_prediction_agent.py:157-173)
- [tf_agents/bandits/agents/utils.py:158-206](tf_agents/bandits/agents/utils.py:158-206)

### Action Masking

Agents support action masking through the `observation_and_action_constraint_splitter` parameter, which:

1. Takes a full observation
2. Returns a tuple of (actual observation, action mask)
3. The action mask is a boolean tensor indicating which actions are valid
4. Only valid actions can be selected during inference

Sources:
- [tf_agents/bandits/agents/greedy_reward_prediction_agent.py:54-56](tf_agents/bandits/agents/greedy_reward_prediction_agent.py:54-56)
- [tf_agents/bandits/policies/greedy_reward_prediction_policy.py:33-36](tf_agents/bandits/policies/greedy_reward_prediction_policy.py:33-36)

### Laplacian Smoothing

For problems where actions have a graph structure (e.g., related actions should have similar rewards), the agents support Laplacian smoothing:

1. A Laplacian matrix represents the action graph structure
2. The smoothing regularizes the reward function to be smooth over the graph
3. This encourages similar rewards for related actions
4. The weight parameter controls the strength of the regularization

Sources:
- [tf_agents/bandits/agents/greedy_reward_prediction_agent.py:69-91](tf_agents/bandits/agents/greedy_reward_prediction_agent.py:69-91)
- [tf_agents/bandits/agents/utils.py:58-154](tf_agents/bandits/agents/utils.py:58-154)

### Constraints

Bandit agents can incorporate constraints on actions through the `constraints` parameter:

1. Constraints are implemented as neural networks
2. They can represent business rules, safety constraints, or other limitations
3. They are trained alongside the reward network
4. During inference, they filter out actions that violate constraints

Sources:
- [tf_agents/bandits/agents/greedy_reward_prediction_agent.py:58-110](tf_agents/bandits/agents/greedy_reward_prediction_agent.py:58-110)

## Usage Examples

### Basic Usage of GreedyRewardPredictionAgent

```python
# Create a reward network
reward_network = q_network.QNetwork(
    input_tensor_spec=observation_spec,
    action_spec=action_spec)

# Create the agent
agent = greedy_reward_prediction_agent.GreedyRewardPredictionAgent(
    time_step_spec=time_step_spec,
    action_spec=action_spec,
    reward_network=reward_network,
    optimizer=tf.keras.optimizers.Adam())

# Train the agent with experiences
loss_info = agent.train(experience_batch)
```

### Using NeuralLinUCBAgent

```python
# Create an encoding network
encoding_network = encoding_network.EncodingNetwork(
    input_tensor_spec=observation_spec,
    fc_layer_params=(64, 32))

# Create the agent
agent = neural_linucb_agent.NeuralLinUCBAgent(
    time_step_spec=time_step_spec,
    action_spec=action_spec,
    encoding_network=encoding_network,
    encoding_network_num_train_steps=1000,
    encoding_dim=32,
    optimizer=tf.keras.optimizers.Adam(),
    alpha=1.0)
```

## Conclusion

The bandit agents in TF-Agents provide a flexible framework for solving contextual multi-armed bandit problems. By choosing the appropriate agent and configuring its exploration strategy, developers can effectively balance exploration and exploitation in a wide range of decision-making scenarios.

For more detailed information about specific bandit agent implementations, see:
- [Greedy Reward Prediction](#4.1)
- [Neural LinUCB](#4.2)
- [Neural Epsilon Greedy and Thompson Sampling](#4.3)

---

